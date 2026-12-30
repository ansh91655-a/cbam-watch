"""국가별 기본값 비교의 자료를 검사하고 사이트에 실을 모양으로 바꾼다.

자료는 셋이다.
- data/countryvalues.json: 법령의 나라별 표에서 프로그램이 만든 값(tools/countries/build.py).
- data/countries.json: 손으로 적는 설명 글. 글마다 그 내용이 적힌 영문 대목(evidence)을 가리키고, 검사는 그 대목이 받아 둔 글에 있는지를 본다.
- sources/countries.json: 나라의 부호와 국문 이름, 처음 화면에 놓는 나라.
꼴이 깨진 것은 '문제'이고 사이트 만들기를 멈춘다. 받아 둔 글과 달라진 것은 '근거 어긋남'으로 알리기만 한다.
검사: python -m tools.publish.countries   (문제가 있으면 0이 아닌 값으로 끝난다)
"""
import re
import sys

from tools.check import style_check
from tools.common.jsonio import read_json
from tools.countries.build import NAMES, TARGET as VALUES
from tools.publish.evidence import DRIFT, evidence_problems, keys_of

SOURCE = "data/countries.json"
CHANGE_SOURCES = {"32026R2865": "amended"}   # 개정 규정마다 그것을 가리키는 근거 자료의 열쇠
SECTOR_NAMES = {"cement": "시멘트", "iron and steel": "철강"}
CODE = re.compile(r"^[A-Z]{2}$")
ROW = re.compile(r"^\d{4,10}$")


def notes_problems(terms):
    listed = terms.get("sources") or []
    sources = {source.get("key") for source in listed}
    found = []
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(terms.get("asOf", ""))):
        found.append(("기준일", "asOf가 날짜가 아님"))
    if not listed or len(sources) != len(listed) or any(not source.get("text") or not str(source.get("url", "")).startswith("https://") for source in listed):
        found.append(("근거 자료", "열쇠, 이름, 주소 가운데 빠지거나 겹친 것이 있음"))
    notes = terms.get("notes") or []
    if not notes or len({note.get("key") for note in notes}) != len(notes):
        found.append(("설명 글", "글이 없거나 열쇠가 겹침"))
    for note in notes:
        where = f"설명 글 {note.get('key', '?')}"
        if not note.get("text") or not keys_of(note) or not set(keys_of(note)) <= sources:
            found.append((where, "글이 없거나 근거 자료를 가리키지 않음"))
            continue
        found += [(where, f"표기: {hit['message']}") for hit in style_check.check(note["text"]) if hit["hard"]]
        found += [(where, f"사이트 안의 링크가 아님: {link}") for link in note.get("links") or [] if not str(link.get("href", "")).startswith("#") or not link.get("text")]
        found += evidence_problems(where, note.get("evidence"))
    return found


def _fits(value):
    """값 한 칸: 0(값 없음)이거나 [직접, 간접 또는 null, 총배출, 생산경로]"""
    if value == 0:
        return True
    if not isinstance(value, list) or len(value) != 4 or not re.match(r"^[A-L]{0,2}$", str(value[3])):
        return False
    numbers = [value[0], value[2]] + ([] if value[1] is None else [value[1]])
    # 총배출은 직접과 간접의 합이다(법령의 표가 셋을 저마다 반올림해 0.01까지 어긋난다)
    return all(isinstance(one, (int, float)) and 0 <= one < 100 for one in numbers) and abs(value[0] + (value[1] or 0) - value[2]) < 0.0151


def values_problems(values, names):
    found = []
    rows, tables = values.get("rows") or [], values.get("values") or {}
    listed = [one.get("code") for one in names.get("countries") or []]
    other = (names.get("other") or {}).get("code")
    if len(set(listed)) != len(listed) or not all(CODE.match(str(code)) for code in listed + [other]) or any(not one.get("ko") or not one.get("name") for one in names.get("countries") or []):
        found.append(("나라 이름", f"{NAMES}: 부호나 이름이 빠지거나 겹침"))
    if set(tables) != set(listed) | {other}:
        found.append(("나라", f"표와 이름의 나라가 다름: {sorted(set(tables) ^ (set(listed) | {other}))[:6]}"))
    if not set(names.get("compare") or []) <= set(listed) or "KR" not in (names.get("compare") or []):
        found.append(("나라", "처음 화면에 놓는 나라(compare)가 표에 없거나 대한민국이 빠짐"))
    if not rows or len(set(rows)) != len(rows) or not all(ROW.match(row) for row in rows):
        found.append(("행", "코드가 없거나 겹침"))
    for code, cells in tables.items():
        if len(cells) != len(rows) or not all(_fits(cell) for cell in cells):
            found.append((f"나라 {code}", "값의 수가 행의 수와 다르거나 값의 꼴이 다름"))
    if other in tables and 0 in tables[other]:
        found.append(("그 밖의 나라와 영역", "값이 빈 행이 있음"))
    return found + changes_problems(values.get("changes") or [], tables, rows)


def changes_problems(changes, tables, rows):
    """개정 규정이 바꾼 표: 해마다 하나씩, 있는 나라의 표를 통째로 담는다."""
    found, years = [], [change.get("from") for change in changes]
    if years != sorted(set(years)) or not all(isinstance(year, int) and year > 2026 for year in years):
        found.append(("개정", f"적용 연도가 없거나 차례가 다름: {years}"))
    for change in changes:
        where, listed = f"개정 {change.get('act', '?')}", change.get("values") or {}
        if not listed or not set(listed) <= set(tables) or {code for code, _ in change.get("sectors") or []} != set(listed):
            found.append((where, "나라가 없거나 바뀐 부문의 나라와 다름"))
        if any(len(cells) != len(rows) or not all(_fits(cell) for cell in cells) for cells in listed.values()):
            found.append((where, "값의 수가 행의 수와 다르거나 값의 꼴이 다름"))
    return found


def problems(terms, values, names):
    """[(자리, 문제)] 목록."""
    if not all(isinstance(one, dict) for one in (terms, values, names)):
        return [("국가별 기본값", f"자료({SOURCE}, {VALUES}, {NAMES})를 읽지 못함")]
    return notes_problems(terms) + values_problems(values, names)


def blocking(found):
    return [row for row in found if not row[1].startswith(DRIFT)]


def public(terms, values, names):
    """사이트에 실을 모양. 근거 대목과 저장소 안의 경로는 뺀다.

    countries: [부호, 국문 이름, 법령의 표에 적힌 이름], other: '그 밖의 나라와 영역'의 [부호, 국문 이름, 영문 이름]
    changes: 개정 규정이 바꾼 표. from(수입 연도)부터 그 나라에는 values 대신 changes의 values를 쓴다. sectors는 바뀐 [나라의 부호, 부문의 국문 이름]이다.
    rows: 값이 적힌 행의 코드, values: 나라의 부호마다 rows와 같은 차례의 값 [직접, 간접(없으면 null), 총배출, 생산경로] 또는 0(값 없음)
    """
    sources = {source["key"]: {"text": source["text"], "url": source["url"]} for source in terms["sources"]}
    triple = lambda one: [one["code"], one["ko"], one["name"]]
    return {
        "asOf": terms["asOf"],
        "source": sources["defaults"],
        "notes": [{"key": note["key"], "text": note["text"], "sources": [sources[key] for key in keys_of(note)], **({"links": note["links"]} if note.get("links") else {})} for note in terms["notes"]],
        "compare": names["compare"],
        "other": triple(names["other"]),
        "countries": [triple(one) for one in names["countries"]],
        "rows": values["rows"],
        "values": values["values"],
        "changes": [{"from": change["from"], "source": sources[CHANGE_SOURCES[change["act"]]], "sectors": [[code, SECTOR_NAMES[sector]] for code, sector in change["sectors"]], "values": change["values"]}
                    for change in values.get("changes") or []],
    }


def main():
    found = problems(read_json(SOURCE, None), read_json(VALUES, None), read_json(NAMES, None))
    for where, what in found:
        print(f"{where}: {what}")
    if not found:
        print("국가별 기본값 자료: 문제 없음")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
