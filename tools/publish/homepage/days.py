"""파일마다의 기준일: 묶음을 만든 때가 아니라 값이 마지막으로 바뀐 날이다. 손으로 적지 않고 자료에서 구한다."""
from tools.common.jsonio import read_json
from tools.publish.report import versions

LAWS = "collected/archive/eur-lex.json"        # 관보에 실린 날이 적힌 법령 목록
TABLES = "collected/archive/eu-tables.json"    # 품목 자료를 만든 부속서의 표와 그 법령의 번호
GUIDE = "data/report/guide.json"


def _rows(path):
    body = read_json(path, []) or []
    return body if isinstance(body, list) else next((value for value in body.values() if isinstance(value, list)), [])


def _latest(found):
    return max((str(day)[:10] for day in found if day), default="")


def prices(book):
    """가격이 새로 실리거나 고쳐진 날"""
    return _latest([row.get("published") or row.get("firstSeen") for row in book.get("prices", [])] + [row.get("at") for row in book.get("revisions", [])])


def goods(tables=TABLES, laws=LAWS):
    """벤치마크와 기본값의 표가 실린 법령이 관보에 게재된 날 가운데 늦은 것"""
    dated = {law.get("celex"): law.get("date") for law in _rows(laws)}
    return _latest(dated.get(table.get("celex")) for table in _rows(tables) if table.get("name") in ("benchmarks", "defaults"))


def uk(values):
    """요율이 새로 공표되거나 고쳐진 날"""
    return _latest([row.get("published") for row in values.get("quarters", [])] + [row.get("at") for row in values.get("revisions", []) if row.get("what") == "rates"])


def news(told):
    """가장 새로운 소식의 날과 소식을 내리거나 고친 날 가운데 늦은 것"""
    return _latest([one["date"] for one in told["items"]] + [one["revised"] for one in told["items"]] + [one["at"] for one in told["withdrawn"]])


def checklist():
    """점검표가 설명하는 보고서 양식의 판을 받은 날"""
    return _latest([((versions.pinned(read_json(GUIDE, {}) or {}) or {}).get("template") or {}).get("date")])
