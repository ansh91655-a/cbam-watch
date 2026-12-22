"""EU 집행위원회가 게시한 기본값 엑셀(나라마다 시트 하나)을 법령의 표와 같은 꼴로 읽는다."""
import pathlib

from tools.common.jsonio import read_json
from tools.common.xlsx import Workbook
from tools.countries import Unreadable, cell, digits, key

DOCUMENT = "1c05d211-80cb-4aaa-8ef0-e08005a95d7e"   # 원문 대장(originals/state.json)의 문서 번호
STATE = "originals/state.json"
HIGHEST = "Annex IV"   # 생산국을 확인할 수 없는 전구물질의 값(나라별 표의 값 가운데 가장 큰 것)
HEAD = "Product CN Code"


def current(state=STATE):
    """받아 둔 판 가운데 가장 새것의 경로. 없으면 None"""
    versions = ((read_json(state, {}).get("docs") or {}).get(DOCUMENT) or {}).get("versions") or []
    file = versions[-1].get("file") if versions else None
    return file if file and pathlib.Path(file).exists() else None


def read(path):
    """({ 나라 이름: { 코드: 값 } }, { 코드: 가장 큰 총배출 값 })"""
    tables, highest = {}, {}
    with Workbook(path) as book:
        for sheet in book.names:
            rows = list(book.rows(sheet))
            if len(rows) < 3 or not str(rows[1][1].get("A") or "").startswith(HEAD):
                continue   # 소개와 판 기록 시트
            name = str(rows[0][1].get("A") or "").strip()
            values = {}
            for line, cells in rows[2:]:
                code = digits(cells.get("A") or "")
                if len(cells) < 2 or len(code) < 4:
                    continue   # 부문 이름만 있는 줄
                where = f"{name} {code}(시트 {line}행)"
                if code in values:
                    raise Unreadable(f"{where}: 같은 코드가 두 번 나옴")
                values[code] = cells.get("C") if name == HIGHEST else cell(cells.get("C"), cells.get("D"), cells.get("E"), cells.get("F"), where)
            if name == HIGHEST:
                highest = {code: float(value.replace(",", ".")) for code, value in values.items() if value and value[0].isdigit()}
            else:
                tables[name] = {code: value for code, value in values.items() if value is not False}
    return tables, highest


def compare(law, book):
    """법령의 표와 엑셀이 다른 자리: [(나라, 코드 또는 '', 무엇)]"""
    named = {key(name): (name, rows) for name, rows in book.items()}
    found = []
    for name, rows in law.items():
        if key(name) not in named:
            found.append((name, "", "엑셀에 없는 나라"))
            continue
        there = named.pop(key(name))[1]
        found += [(name, code, "한쪽에만 있는 코드") for code in sorted(set(rows) ^ set(there))]
        found += [(name, code, f"법령 {rows[code]}, 엑셀 {there[code]}") for code in rows if code in there and rows[code] != there[code]]
    return found + [(name, "", "법령에 없는 나라") for name, _ in named.values()]
