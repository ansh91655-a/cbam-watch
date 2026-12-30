"""기본값 이행규정 부속서 II(간접배출량을 기본값으로 정할 때 쓰는 나라별 전력 배출계수)에서 대한민국의 줄만 읽는다.

이 표는 국제에너지기구의 자료로 만든 것이라 비영리 조건이 붙어 있다. 그래서 표를 옮겨 싣지 않고, 설명 글의 근거로 삼을 한 줄만 받아 둔다.
"""
import re

from tools.common import htmlgrid

KOREA = re.compile(r"korea", re.I)
NOT_KOREA = re.compile(r"democratic", re.I)
FACTOR = re.compile(r"^\d,\d{1,4}$")
HEAD = "emission factor"


def korea_lines(pages):
    """(줄 목록, 표의 수, 행의 수, 사유). 줄은 '법령에 적힌 나라 이름|배출계수' 하나다."""
    found = []
    for html in pages:
        for table in htmlgrid.grids(html):
            if not any(HEAD in cell.lower() for row in table["rows"][:2] for cell in row):
                continue
            found += [(row[0].strip(), row[-1].strip()) for row in table["rows"] if KOREA.search(row[0]) and not NOT_KOREA.search(row[0]) and FACTOR.match(row[-1].strip())]
    kept = list(dict.fromkeys(found))
    if len(kept) != 1:
        return [], 0, 0, f"대한민국의 전력 배출계수가 {len(kept)}개임: {kept[:3]}"
    return ["", "|".join(kept[0])], 1, 1, ""
