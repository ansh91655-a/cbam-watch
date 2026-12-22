"""양식에 든 품목 목록(CN 코드 573개)을 품목별 조회 자료로 바꾼다.

만드는 것: {"sectors": [[부호, 이름]], "categories": {품목군: {ko, routes, params}}, "groups": [권장 생산공정], "codes": [[숫자만, 적는 꼴, groups의 자리, 영문 품명, 벤치마크 유형의 글자들]]}

양식은 D 시트에서 코드를 표시하면 이 목록을 보고 권장 생산공정, 간접배출량을 산정하는지, 기능단위를 채우고,
E 시트의 생산경로 목록과 I 시트의 벤치마크 유형, 부문별 추가 정보도 품목군에 맞춰 연다. 값은 목록에 적힌 그대로 옮기고, 국문 이름만 data/report/names.json에서 붙인다.
전구물질의 목록은 쓰지 않는다. 양식의 목록이 이행규정 (EU) 2025/2547 부속서 I과 달라서다(페로니켈의 전구물질이 암모니아로 적혀 있다).
"""
from tools.common.xlsx import Workbook

GOODS = "DefaultCNinfo"
GOODS_ROWS = (8, 600)
CONSTANTS = "Parameters_Constants"
ROUTE_ROWS = (258, 279)      # 품목군마다의 생산경로 목록
PARAM_ROWS = (281, 302)      # 품목군마다 I 시트에 더 적는 정보
ROUTE_COLUMNS = "GHIJKLMNOP"
PRODUCTS = "I_Processes&Products"
PRODUCT_HEAD = 88            # I 시트 제품 표의 머리(여기에 있는 정보만 사업자에게 묻는다)
EMPTY = ("n.a.", "", None)
AUTO = ("Clinker factor",)   # I 시트에서 잠겨 있는 칸: 양식이 스스로 계산한다


class Unreadable(Exception):
    """목록의 짜임이 기대와 다르다."""


def _text(value):
    return " ".join(str(value if value is not None else "").split())


def _table(book, rows, head_name):
    """'CBAM good'으로 시작하는 표: (머리, {품목군: 칸들})."""
    listed = list(book.rows(CONSTANTS, *rows))
    if not listed or _text(listed[0][1].get("A")) != head_name:
        raise Unreadable(f"{CONSTANTS} {rows[0]}행이 '{head_name}'의 머리가 아님")
    return listed[0][1], {_text(cells["A"]): cells for _, cells in listed[1:] if cells.get("A")}


def _routes(book):
    _, rows = _table(book, ROUTE_ROWS, "CBAM good")
    return {name: [_text(cells[one]) for one in ROUTE_COLUMNS if cells.get(one) not in EMPTY] for name, cells in rows.items()}


def _params(book):
    head, rows = _table(book, PARAM_ROWS, "CBAM good")
    asked = {_text(value) for _, cells in book.rows(PRODUCTS, PRODUCT_HEAD, PRODUCT_HEAD) for value in cells.values()}
    flags = [(column, _text(name)) for column, name in head.items() if len(column) == 2 or column >= "K"]
    return {name: [param for column, param in flags if cells.get(column) is True and param in asked] for name, cells in rows.items()}


def read(path):
    """양식의 목록: (품목들, 생산경로, 부문별 추가 정보). 국문 이름은 붙이지 않은 것이다."""
    with Workbook(path) as book:
        goods = []
        for _, cells in book.rows(GOODS, *GOODS_ROWS):
            if _text(cells.get("B")) == "end":
                break
            goods.append(cells)
        if len(goods) < 500 or not all(isinstance(one.get("H"), bool) for one in goods):
            raise Unreadable(f"{GOODS}의 품목 목록을 읽지 못함({len(goods)}줄)")
        return goods, _routes(book), _params(book)


def build(path, names):
    """(사이트에 싣는 조회 자료, 국문 이름이 없는 영문 이름들)."""
    goods, routes, params = read(path)
    unnamed = set()

    def korean(kind, name):
        found = names[kind].get(name)
        if found is None:
            unnamed.add(f"{kind}: {name}")
        return found or name

    groups, places, codes = [], {}, []
    for cells in goods:
        sector, category, group = (_text(cells.get(one)) for one in "BFG")
        bubble, letters, unit = _text(cells.get("L")), _text(cells.get("Q")), _text(cells.get("R"))
        key = (sector, category, group, cells["H"], cells["I"], cells["J"], cells["K"], bubble, unit)
        if key not in places:
            places[key] = len(groups)
            groups.append({
                "sector": korean("sectors", sector)[0], "category": category, "en": group, "ko": korean("groups", group),
                "indirect": "yes" if cells["H"] else ("precursor" if cells["I"] else "no"),
                "gases": [name for name, on in (("n2o", cells["J"]), ("pfc", cells["K"])) if on],
                "bubble": "" if bubble in EMPTY else korean("bubbles", bubble),
                "unit": korean("units", unit) if unit else "",
            })
        codes.append([_text(cells["D"]), _text(cells["C"]), places[key], _text(cells.get("E")), "".join(one for one in letters if one.isalpha())])
    used = sorted({one["category"] for one in groups})
    categories = {name: {
        "ko": korean("categories", name),
        "routes": [[korean("routes", one), one] for one in routes.get(name, [])],
        "params": [[korean("params", one), one] + (["auto"] if one in AUTO else []) for one in params.get(name, [])],
    } for name in used}
    sectors = [[key, name] for key, name in names["sectors"].values()]
    return {"sectors": sectors, "categories": categories, "groups": groups, "codes": codes}, sorted(unnamed)
