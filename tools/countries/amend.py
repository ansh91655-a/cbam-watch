"""부속서 I의 일부 행만 바꾼 개정 규정의 표를 읽어, 그해부터 적용되는 나라별 표를 만든다(tools/archive/amended.py가 받아 둔 글).

개정 규정에는 바뀐 나라의 바뀐 부문만 실려 있고, 그 부문의 행은 모두 새 행으로 대체된다. 새 행에 값이 없으면('-') 앞의 값이 남는 것이 아니라 값이 없는 것이 된다.
부문의 행을 빠짐없이 읽었는지는 '그 밖의 나라와 영역' 표에 있는 같은 부문의 코드와 견주어 확인한다.
"""
import pathlib
import re

from tools.countries import OTHER, Unreadable, cell, key, law

# 개정마다: 받아 둔 글과, 바뀐 값을 적용하는 첫 수입 연도
CHANGES = [{"from": 2027, "path": "collected/archive/pages/eu-tables/countries-2027.txt"}]
# 부속서 I의 부문 이름과 그 부문의 코드가 시작하는 숫자
SECTORS = {"cement": ("2507", "2523"), "iron and steel": ("2601", "72", "73")}
SECTOR = re.compile(r"^\[바뀐 부문\] (.+)$")


def read(path):
    """(법령 번호, [{ name, sector, rows: { 코드: 값 } }])"""
    file = pathlib.Path(path)
    if not file.exists():
        raise Unreadable(f"받아 둔 개정 규정의 표가 없음: {path}")
    text = file.read_text(encoding="utf-8")
    act = law.ACT.search(text)
    if not act:
        raise Unreadable(f"{path}: 법령의 주소가 없음")
    found, name = [], ""
    for line in text.split("\n"):
        title, sector = law.TITLE.match(line), SECTOR.match(line)
        if title:
            name = title.group(2).strip()
        elif sector:
            found.append({"name": name, "sector": sector.group(1).strip().lower(), "rows": {}})
        elif found and "|" in line:
            code, *values = line.split("|")
            if len(values) != 4 or not code.isdigit() or code in found[-1]["rows"]:
                raise Unreadable(f"{name}: 읽지 못한 줄이거나 겹친 코드 '{line[:60]}'")
            found[-1]["rows"][code] = cell(*values, f"{name} {code}")
    if not found:
        raise Unreadable(f"{path}: 바뀐 부문을 찾지 못함")
    return act.group(1), found


def merged(tables, changed):
    """{ 표의 나라 이름: { 코드: 값 } }: 바뀐 부문의 행을 새 행으로 바꿔 넣은 나라의 표만."""
    names, after = {key(name): name for name in tables}, {}
    for one in changed:
        name = names.get(key(one["name"]))
        starts = SECTORS.get(one["sector"])
        if not name or not starts:
            raise Unreadable(f"모르는 나라이거나 부문: {one['name']}, {one['sector']}")
        rows = {code: value for code, value in one["rows"].items() if value is not False}
        expected = {code for code in tables[OTHER] if code.startswith(starts)}
        if set(rows) != expected:
            raise Unreadable(f"{name} {one['sector']}: 바뀐 행의 코드가 부문의 코드와 다름 {sorted(set(rows) ^ expected)[:5]}")
        kept = after.get(name) or {code: value for code, value in tables[name].items()}
        after[name] = {**{code: value for code, value in kept.items() if not code.startswith(starts)}, **rows}
    return after
