"""받아 둔 기본값 이행규정 부속서 I의 나라별 표를 읽는다(tools/archive/tables.py의 countries가 받아 둔 글)."""
import pathlib
import re

from tools.countries import OTHER, Unreadable, cell

SOURCE = "collected/archive/pages/eu-tables/countries.txt"
TITLE = re.compile(r"^\[표 (\d+)\] (.+)$")
ACT = re.compile(r"^\[주소\].*CELEX:(\w+)", re.M)
FEWEST = 100   # 나라별 표가 이보다 적으면 글을 덜 받은 것으로 본다


def read(path=SOURCE):
    """(법령 번호, { 나라 이름: { 코드: 값 } })"""
    file = pathlib.Path(path)
    if not file.exists():
        raise Unreadable(f"받아 둔 표가 없음: {path}")
    text = file.read_text(encoding="utf-8")
    act = ACT.search(text)
    if not act:
        raise Unreadable("받아 둔 글에 법령의 주소가 없음")
    tables, rows, name = {}, None, ""
    for line in text.split("\n"):
        title = TITLE.match(line)
        if title:
            name = title.group(2).strip()
            if name in tables:
                raise Unreadable(f"같은 이름의 표가 둘임: {name}")
            rows = tables[name] = {}
            continue
        if rows is None or "|" not in line:
            continue
        parts = line.split("|")
        if len(parts) != 5 or not parts[0].isdigit():
            raise Unreadable(f"{name}: 읽지 못한 줄 '{line[:60]}'")
        code, *values = parts
        if code in rows:
            raise Unreadable(f"{name}: 같은 코드가 두 번 나옴 {code}")
        rows[code] = cell(*values, f"{name} {code}")
    if len(tables) < FEWEST or OTHER not in tables:
        raise Unreadable(f"나라별 표가 {len(tables)}개뿐이거나 '{OTHER}' 표가 없음")
    return act.group(1), {name: {code: value for code, value in rows.items() if value is not False} for name, rows in tables.items()}
