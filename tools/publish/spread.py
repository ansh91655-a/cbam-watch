"""부속서의 대한민국 기본값을 부문과 품목 묶음마다 모아 사이트의 data/spread.json으로 만든다. 해설서와 부문별 정보의 '기본값의 분포' 그림이 쓴다.

값은 비용 추정의 자료(data/calc-goods.json: 이행규정의 표에서 뽑은 것)에서 오고, 이 프로그램은 값을 고치지 않는다(중앙값만 셈한다).
대한민국 표에 값이 있는 항목만 넣는다. 대한민국 표에 값이 없어 '그 밖의 나라와 영역' 표의 값을 쓰는 항목은 뺀다.
묶음은 sources/value-groups.json에 적는다. 어느 묶음에도 들지 않는 항목이 있거나 묶음이 비면 문제로 알린다(표가 바뀐 것이다).

꼴: {"unit": "tCO2e/t", "left": 뺀 항목의 수, "rows": [{"origin": "kr", "level": "sector"|"group", "sector", "name", "href", "values": [작은 것부터], "middle": 중앙값}]}
"""
import statistics

from tools.common.jsonio import read_json

GOODS = "data/calc-goods.json"
GROUPS = "sources/value-groups.json"
SECTORS = "sources/sectors.json"
ORIGIN = "kr"
UNIT = "tCO2e/t"


def _digits(text):
    return "".join(one for one in str(text) if one.isdigit())


def _row(level, sector, name, values):
    values = sorted(values)
    # 수가 짝수면 가운데 두 값의 평균이 된다. 표에 있는 자릿수까지만 적는다
    return {"origin": ORIGIN, "level": level, "sector": sector, "name": name, "href": f"#sector-{sector}.values", "values": values, "middle": round(statistics.median(values), 3)}


def build(goods, groups, sectors):
    """(본문, 문제들)."""
    sector_of = {pair["row"]: good["sector"] for good in goods.get("goods", []) for pair in good.get("defaults", [])}
    rows = [(at, row) for at, row in enumerate(goods.get("rows", [])) if at in sector_of]
    own = [(sector_of[at], _digits(row["shown"]), row["total"]) for at, row in rows if row["origin"] == ORIGIN]
    found, problems, placed = [], [], set()
    for sector in sectors.get("sectors", []):
        values = [total for key, _, total in own if key == sector["key"]]
        if values:
            found.append(_row("sector", sector["key"], sector["name"], values))
    for group in groups.get("groups", []):
        low, high = group["from"], group["to"]
        inside = [at for at, (key, code, _) in enumerate(own) if key == group["sector"] and low <= code[:len(low)] <= high]
        if not inside:
            problems.append(f"기본값의 묶음이 빔: {group['name']}")
            continue
        if placed & set(inside):
            problems.append(f"기본값의 묶음이 겹침: {group['name']}")
        placed |= set(inside)
        found.append(_row("group", group["sector"], group["name"], [own[at][2] for at in inside]))
    grouped = {group["sector"] for group in groups.get("groups", [])}
    problems += [f"묶음에 들지 않은 기본값: {code}" for at, (key, code, _) in enumerate(own) if key in grouped and at not in placed]
    return {"unit": UNIT, "left": len(rows) - len(own), "rows": found}, problems


def load():
    return build(read_json(GOODS, {}), read_json(GROUPS, {}), read_json(SECTORS, {}))


if __name__ == "__main__":
    body, wrong = load()
    for row in body["rows"]:
        print(f"{row['level']:6} {row['sector']:12} {row['name']}: {len(row['values'])}개, {row['values'][0]}~{row['values'][-1]}, 중앙값 {row['middle']}")
    print(f"뺀 항목 {body['left']}개, 문제 {len(wrong)}건")
    for one in wrong:
        print(one)
