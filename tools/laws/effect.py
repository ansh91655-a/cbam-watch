"""다른 법령을 고치는 법령의 글에서 어느 부속서를 고치는지, 언제부터 적용되는지를 읽는다(tools/laws/currency.py가 쓴다).

제목에 부속서가 적히지 않은 법령이 있다("amending Implementing Regulation (EU) 2025/2621 as regards certain default values"). 그때는 조문의
"Annex I is amended in accordance with …", "Annex II is replaced by …"에서 읽는다. 받아 둔 글이 없으면 빈 것으로 둔다.
"""
import pathlib
import re

FOLDERS = ("collected/archive/pages/eu-acts", "collected/archive/pages/eur-lex-docs")
MONTHS = {name: index + 1 for index, name in enumerate("January February March April May June July August September October November December".split())}
ANNEX = re.compile(r"^Annex(?:es)? ([IVX]+(?:(?:, | and )[IVX]+)*) (?:is|are) (?:amended in accordance with|replaced by|corrected in accordance with) ", re.M)
APPLIES = re.compile(r"^(?:\d+\. )?(?:It|This Regulation) shall apply from (\d{1,2}) (" + "|".join(MONTHS) + r") (\d{4})", re.M)


def text_of(celex, folders=FOLDERS):
    for folder in folders:
        path = pathlib.Path(folder) / f"{celex}.txt"
        if path.is_file():
            return path.read_text(encoding="utf-8")
    return ""


def annexes(text):
    """고치는 부속서의 이름들(적힌 차례대로)."""
    return list(dict.fromkeys(name for hit in ANNEX.finditer(text) for name in re.findall(r"[IVX]+", hit.group(1))))


def applies(text):
    """적용을 시작하는 날(2027-01-01 꼴). 따로 적혀 있지 않으면 빈 글."""
    hit = APPLIES.search(text)
    return f"{hit.group(3)}-{MONTHS[hit.group(2)]:02d}-{int(hit.group(1)):02d}" if hit else ""
