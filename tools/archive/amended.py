"""기본값 이행규정 부속서 I을 일부만 고친 규정의 표를 읽는다: "In the table for X, the rows for the goods in the Y sector are replaced by the following".

부속서를 통째로 갈아 끼운 정정 규정과 달리, 고친 규정에는 바뀐 나라의 바뀐 부문만 실려 있다. 나라와 부문을 표 바로 앞의 글에서 읽고,
값은 나라별 표(tools/archive/tables.py의 country_lines)와 같은 꼴로 적는다. 갈아 끼우는 글이라 표의 처음과 끝에 붙은 따옴표와 구두점은 뺀다.
"""
import re

REPLACED = re.compile(r"in the table for (?P<name>.+?), the rows for the goods in the (?P<sector>.+?) sector are replaced by the following", re.I)
CODE = re.compile(r"^\d{4,10}$")
COLUMNS = 6   # 코드, 품목, 직접, 간접, 합계, 생산경로
AROUND = " ‘’“”;."
SECTOR = "[바뀐 부문]"


def country_lines(tables):
    """(줄 목록, 표의 수, 행의 수, 사유). 표마다 '[표 번호] 나라 이름', '[바뀐 부문] 부문', '코드|직접|간접|합계|생산경로'의 줄을 적는다."""
    lines, count, rows = [], 0, 0
    for table in tables:
        said = REPLACED.search(table["caption"])
        if not said:
            continue
        if len(table["rows"][0]) != COLUMNS:
            return [], 0, 0, f"{table['caption'][:80]}의 표가 {len(table['rows'][0])}열임(나라별 표는 {COLUMNS}열로 읽는다)"
        lines += ["", f"[표 {table['number']}] {said['name'].strip()}", f"{SECTOR} {said['sector'].strip()}"]
        for row in table["rows"]:
            cells = [cell.strip(AROUND) for cell in row]
            code = re.sub(r"\s", "", cells[0])
            if CODE.match(code):
                lines.append("|".join([code] + cells[2:]))
                rows += 1
        count += 1
    return lines, count, rows, "" if rows else "바뀐 행을 적은 표를 찾지 못함"
