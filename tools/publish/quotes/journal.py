"""관보의 발췌: 문서의 이름과 채택일, 게재일을 위에 모으고, 조문의 문장을 조 번호 아래에 둔다."""
import re

from tools.publish.quotes.lines import DOTTED, date_of, is_sentence, korean

NUMBER = re.compile(r"^(?:[A-Z]/)?\d{4}/\d+$")
OF = re.compile(r"^of (\d{1,2} [A-Z][a-z]+ \d{4})$")
ARTICLE = re.compile(r"^(?:Article|Annex|ANNEX)\s+[\dIVXLC]+[a-z]?$")
SIGNED = re.compile(r"^Done at ")
SMALL = {"OF", "ON", "THE", "AND", "TO", "A", "FOR", "IN"}


def fits(rows):
    return len(rows) > 2 and bool(NUMBER.match(rows[0])) and bool(DOTTED.match(rows[1]))


def _cased(text):
    """모두 대문자로 적힌 법령의 종류를 본문에서 쓰는 꼴로: COMMISSION IMPLEMENTING REGULATION (EU) 2026/1740 → Commission Implementing Regulation (EU) 2026/1740"""
    words = []
    for word in text.split():
        plain = word.isupper() and word.isalpha() and len(word) > 1
        words.append(word.lower() if plain and word in SMALL and words else word.capitalize() if plain else word)
    return " ".join(words)


def read(rows):
    published, act, adopted, name, parts = date_of(rows[1]), "", None, "", []
    for row in rows[2:]:
        signed = OF.match(row)
        if signed and not adopted:
            adopted = date_of(signed.group(1))
        elif not act and row.isupper() or (not act and re.match(r"^[A-Z]{4,} [A-Z]{4,}", row)):
            act = row
        elif SIGNED.match(row):
            continue
        elif ARTICLE.match(row):
            parts.append({"kind": "h", "text": row})
        elif is_sentence(row):
            parts.append({"kind": "p", "text": row})
        elif parts and parts[-1]["kind"] == "h":   # 조의 제목은 조 번호에 잇는다
            parts[-1]["text"] = f"{parts[-1]['text']} {row}"
        elif not name and not parts and row[0].islower():  # 이름은 'amending …', 'on …', 'laying down …'으로 시작한다
            name = row
    title = " ".join(piece for piece in (_cased(act), f"of {adopted_text(rows)}" if adopted else "", name) if piece)
    facts = [["채택", korean(adopted)]] if adopted else []
    facts.append(["관보 게재", f"{korean(published)}({rows[0]})"])
    kept = [part for at, part in enumerate(parts) if part["kind"] != "h" or (at + 1 < len(parts) and parts[at + 1]["kind"] == "p")]
    return {"title": title, "facts": facts, "parts": kept}


def adopted_text(rows):
    return next((OF.match(row).group(1) for row in rows if OF.match(row)), "")
