"""줄 하나의 자리를 짧은 글로 적고 읽는다. 옆의 파일(tools.lawshape.side)이 이 글을 줄마다 하나씩 담는다.

꼴: <종류><단계>[#<묶음>][@<표>.<줄>.<칸>[.<칸 수>.<줄 수>[.h]]]
- 종류: p 문단, m 항목의 번호 칸, h1–h9 제목(단계는 적지 않는다), cap 표의 제목, note 각주, art 조의 머리, sub 조의 이름, doc 문서나 부속서의 제목
- 단계: 둘러싼 항목의 수. 0이면 적지 않는다. 표 안에서는 그 칸 안에서의 단계다
- 묶음: 번호가 붙은 항(1., 2.)을 감싼 칸의 번호. 같은 항에 딸린 문단인지 가리는 데 쓴다
- 표: 문서 안에서의 표의 차례, 줄, 칸(1부터), 합쳐진 칸 수와 줄 수, 머리 칸이면 h
예: "m2"(두 번째 단계 항목의 번호), "p1#4"(4번 묶음 안의 첫 단계 문단), "p@3.1.2"(세 번째 표의 첫 줄 둘째 칸)
"""
import re

PLACE = re.compile(r"^(h[1-9]|p|m|cap|note|art|sub|doc)(\d*)(?:#(\d+))?(?:@(\d+)\.(\d+)\.(\d+)(?:\.(\d+)\.(\d+)(\.h)?)?)?$")


def write(kind, depth=0, group=0, cell=None):
    """자리를 글로. cell은 {"table", "row", "column", "cols", "rows", "head"}다."""
    text = kind + (str(depth) if depth else "") + (f"#{group}" if group else "")
    if cell:
        text += f"@{cell['table']}.{cell['row']}.{cell['column']}"
        if cell.get("cols", 1) > 1 or cell.get("rows", 1) > 1 or cell.get("head"):
            text += f".{cell.get('cols', 1)}.{cell.get('rows', 1)}" + (".h" if cell.get("head") else "")
    return text


def read(text):
    """글을 자리로: {"kind", "depth", "group", "cell"}. 꼴이 아니면 문단으로 본다."""
    hit = PLACE.match(text or "p")
    if not hit:
        return {"kind": "p", "depth": 0, "group": 0, "cell": None}
    kind, depth, group, table, row, column, cols, rows, head = hit.groups()
    cell = None
    if table:
        cell = {"table": int(table), "row": int(row), "column": int(column), "cols": int(cols or 1), "rows": int(rows or 1), "head": bool(head)}
    return {"kind": kind, "depth": int(depth or 0), "group": int(group or 0), "cell": cell}
