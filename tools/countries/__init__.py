"""국가별 기본값 비교(#countries)의 값을 법령의 표에서 읽는다.

- law: 받아 둔 기본값 이행규정 부속서 I의 나라별 표(collected/archive/pages/eu-tables/countries.txt)를 읽는다.
- workbook: EU 집행위원회가 같은 표를 옮겨 게시한 엑셀을 같은 꼴로 읽는다. 법적 효력은 법령에 있으므로 값은 법령에서 가져오고, 엑셀은 표를 바르게 읽었는지 확인하는 데만 쓴다.
- build: data/countryvalues.json을 만든다. compare: 법령과 엑셀에서 읽은 값이 다른 자리를 찾는다.
두 자료를 읽은 결과는 { 나라 이름: { 코드(숫자만): (직접, 간접, 총배출, 생산경로) } }이다. 값이 없으면('-') None, '아래의 행을 보라'고만 적힌 행은 뺀다.
"""
import re

OTHER = "Other Countries and Territories"
NUMBER = re.compile(r"^\d+,\d+$")
ROUTE = re.compile(r"\(([A-L])\)")
NOTHING = {"-", "–", ""}


class Unreadable(Exception):
    """표가 기대한 모양이 아닐 때. 무엇이 다른지 글로 알린다."""


def digits(code):
    return re.sub(r"\D", "", str(code))


def key(name):
    """나라 이름을 견주는 꼴: 따옴표와 빈칸, 대소문자의 차이를 없앤다."""
    return " ".join(str(name).replace("’", "'").split()).lower()


def number(text, where):
    if not NUMBER.match(text):
        raise Unreadable(f"{where}: 수가 아닌 값 '{text}'")
    return float(text.replace(",", "."))


def cell(direct, indirect, total, route, where):
    """값 네 칸을 읽는다: (직접, 간접(해당 없으면 None), 총배출, 생산경로 글자들). 값이 없으면 None, '아래를 보라'이면 False."""
    direct, indirect, total, route = (str(one or "").strip() for one in (direct, indirect, total, route))
    if total.lower() == "see below":
        return False
    if total in NOTHING:
        if direct not in NOTHING or indirect not in NOTHING | {"N/A"}:
            raise Unreadable(f"{where}: 총배출 값만 비어 있음")
        return None
    routes = "".join(ROUTE.findall(route))
    if ROUTE.sub("", route).replace("/", "").strip():
        raise Unreadable(f"{where}: 모르는 생산경로 표시 '{route}'")
    return number(direct, where), None if indirect == "N/A" else number(indirect, where), number(total, where), routes
