"""quote가 발췌(excerpt)에 있는 글자로만 되어 있는지 본다. 손으로 옮긴 표에서 수나 이름이 달라지는 일을 막는다.

- 영문은 발췌에 그대로 있어야 한다. 띄어쓰기의 차이는 무시한다(PDF에서 줄이 바뀐 자리). 법령의 이름은 대소문자의 차이도 무시한다.
- 국문이 섞인 글(이름, 날짜, note)은 그 안의 수와 날짜, 영문 낱말이 발췌나 요약에 있어야 한다.
"""
import re

from tools.check import dates
from tools.publish.quotes.lines import date_of, split

HANGUL = re.compile(r"[가-힣]")
TOKEN = re.compile(r"[A-Za-zÀ-ž]{2,}|\d+(?:[.,]\d+)*")
CUT = "…"  # 문장을 다 옮기지 않은 자리
NAMES = re.compile(r"제3국|[1-4]분기")  # 말의 일부인 수. 원문에는 third country, First quarter처럼 글자로 적혀 있다


def _bare(text):
    return re.sub(r"\s+", "", text)


def _days(text):
    """글에 적힌 날짜들. 날짜만 적힌 줄(30Sep2026 따위)은 줄마다 따로 읽는다."""
    found = {tuple(day) for day in dates.find(text)[0]}
    return found | {date_of(line) for line in split(text) if date_of(line)}


def texts(quote):
    """(어디, 글)의 줄: 제목, 문장, 표의 칸, 날짜 따위. 두 말로 적은 칸([국문, 원문])은 둘로 나눈다."""
    def both(where, value):
        return [(where, str(piece)) for piece in (value if isinstance(value, list) else [value]) if str(piece).strip()]
    found = both("제목", quote.get("title", ""))
    for name, value in quote.get("facts", []):
        found += both("정보", name) + both("정보", value)
    for part in quote.get("parts", []):
        found += both("본문", part["text"])
    table = quote.get("table", {})
    for row in [table.get("head", []), *table.get("rows", [])]:
        for cell in row:
            found += both("표", cell)
    return found


def _missing(text, source, near):
    """이 글에서 근거를 찾지 못한 것. source는 발췌, near는 발췌와 요약이다(국문이 섞인 글은 요약의 말도 근거로 친다)."""
    whole = date_of(text)
    if whole:
        return [] if whole in _days(source) else [text]
    if not HANGUL.search(text):
        return [piece.strip()[:60] for piece in text.split(CUT) if _bare(piece) and _bare(piece) not in _bare(source)]
    left = dates.find(NAMES.sub("", text))
    lost = ["-".join(str(part) for part in day) for day in left[0] if tuple(day) not in _days(near)]
    words = set(TOKEN.findall(dates.find(near)[1])) | set(TOKEN.findall(near))
    return lost + [word for word in TOKEN.findall(left[1]) if word not in words]


def problems(quote, excerpt, summary=""):
    """[어디: 무엇]의 줄. 비어 있으면 모두 발췌에 있다."""
    source, near = str(excerpt or ""), f"{excerpt or ''}\n{summary or ''}"
    found = []
    for where, text in texts(quote):
        lost = _missing(text.casefold(), source.casefold(), near.casefold()) if where == "제목" else _missing(text, source, near)
        found += [f"{where}: {piece}" for piece in lost]
    if quote.get("note"):
        found += [f"설명: {piece}" for piece in _missing(quote["note"], near, near)]
    return found
