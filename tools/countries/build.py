"""국가별 기본값 비교에 쓰는 값(data/countryvalues.json)을 받아 둔 법령의 표에서 만든다.

- rows: 값이 적힌 행의 코드(4, 6, 8자리 CN이거나 10자리 TARIC). 모든 나라의 표에 나오는 코드를 '그 밖의 나라와 영역' 표의 차례로 적는다.
- values: 나라의 부호마다 rows와 같은 차례의 값. [직접배출, 간접배출(직접배출량만 세는 품목은 null), 총배출, 생산경로]이고, 그 나라의 표에 값이 없으면 0이다.
  값이 없는 품목에는 '그 밖의 나라와 영역'(XX)의 값이 적용된다(부속서 I의 규칙). 그 셈은 화면이 한다(site/js/countries/compare.js).
나라의 부호와 국문 이름은 sources/countries.json에 있다. 거기에 없는 나라가 표에 나오면 멈춘다.

만들기: python -m tools.countries.build          (data/countryvalues.json을 고쳐 쓴다)
견주기: python -m tools.countries.build --check  (받아 둔 표로 다시 만든 것과 다르거나, EU 집행위원회의 엑셀과 다른 값이 있으면 0이 아닌 값으로 끝난다)
"""
import json
import pathlib
import sys

from tools.common.jsonio import read_json
from tools.countries import OTHER, Unreadable, key, law, workbook

NAMES = "sources/countries.json"
TARGET = "data/countryvalues.json"
ABOUT = "받아 둔 법령의 표에서 프로그램(tools.countries.build)이 만든 자료입니다. 손으로 고치지 않습니다."


def codes_of(names):
    """{ 견주는 꼴의 나라 이름: 부호 }"""
    listed = names["countries"] + [names["other"]]
    found = {key(one["name"]): one["code"] for one in listed}
    if len(found) != len(listed) or len(set(found.values())) != len(listed):
        raise Unreadable(f"{NAMES}: 이름이나 부호가 겹침")
    return found


def build(names=None, source=law.SOURCE):
    act, tables = law.read(source)
    codes = codes_of(names or read_json(NAMES, {}))
    unknown = [name for name in tables if key(name) not in codes]
    missing = set(codes) - {key(name) for name in tables}
    if unknown or missing:
        raise Unreadable(f"{NAMES}에 없는 나라: {unknown}, 표에 없는 나라: {sorted(missing)}")
    base = tables[OTHER]
    rows = [code for code, value in base.items() if value]
    strays = sorted({code for values in tables.values() for code, value in values.items() if value} - set(rows))
    if strays:
        raise Unreadable(f"'{OTHER}' 표에 값이 없는 코드가 다른 나라의 표에 있음: {strays[:5]}")
    values = {codes[key(name)]: [list(found[code]) if found.get(code) else 0 for code in rows] for name, found in tables.items()}
    return {"about": ABOUT, "builtFrom": {"act": act, "path": source, "tables": len(tables)}, "rows": rows, "values": dict(sorted(values.items()))}


def dump(body):
    """파일에 쓸 글: 나라마다 한 줄. 표가 바뀌었을 때 어느 나라가 달라졌는지 한눈에 보인다."""
    line = lambda value: json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    lines = ["{", f' "about": {line(body["about"])},', f' "builtFrom": {line(body["builtFrom"])},', f' "rows": {line(body["rows"])},', ' "values": {']
    lines += [f'  "{code}": {line(values)}{"," if at < len(body["values"]) - 1 else ""}' for at, (code, values) in enumerate(body["values"].items())]
    return "\n".join(lines + [" }", "}"]) + "\n"


def differences(source=law.SOURCE, file=None):
    """EU 집행위원회의 엑셀과 다른 자리. 엑셀을 받아 두지 않았으면 빈 목록"""
    file = file or workbook.current()
    return workbook.compare(law.read(source)[1], workbook.read(file)[0]) if file else []


def main(argv):
    try:
        body, apart = build(), differences()
    except Unreadable as problem:
        print(f"국가별 기본값을 만들지 못함: {problem}")
        return 1
    for name, code, what in apart[:20]:
        print(f"엑셀과 다름: {name} {code}: {what}")
    if "--check" in argv:
        same = read_json(TARGET, None) == body
        print("국가별 기본값이 받아 둔 표와 같음" if same else f"국가별 기본값({TARGET})이 받아 둔 표로 다시 만든 것과 다름: python -m tools.countries.build")
        return 0 if same and not apart else 1
    pathlib.Path(TARGET).write_text(dump(body), encoding="utf-8")
    print(f"{TARGET}: 나라별 표 {len(body['values'])}개, 품목 행 {len(body['rows'])}개, 엑셀과 다른 자리 {len(apart)}곳")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
