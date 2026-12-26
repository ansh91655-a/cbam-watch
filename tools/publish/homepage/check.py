"""묶음의 검사. 둘로 나뉜다.

- stops: 묶음을 쓰지 못하게 하는 것. 파일이 비었거나, 꼭 있어야 할 칸이나 기준일이 없다
- tells: 알리기만 하는 것. 규제 자료에 없는 번호, 등급을 모르는 출처, 바로 반영되는 자료(가격, 영국 요율)에 생긴 처음 보는 칸, 비어도 되는 칸인데 자료 전체에서 사라진 것
어느 쪽도 사이트의 배포를 멈추지 않는다.
"""
import collections
import re

from tools.publish.homepage import rows

DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
# 파일마다 줄에 꼭 있어야 할 칸. 값이 비어도 되는 칸은 넣지 않는다(가격의 published, 소식의 revised)
NEED = {
    "prices": ("period", "kind", "label", "from", "to", "value", "assumed"),
    "goods": ("code", "text", "sector", "b", "defaults"),
    "uk": ("period", "label", "from", "to", "published", "rates"),
    "duties": ("id", "date", "scheme", "title", "who", "basis", "link"),
    "rules": ("id", "name", "official", "stage", "summary", "status", "link"),
    "news": ("id", "date", "dated", "title", "summary", "topic", "source", "link"),
    "checklist": ("title", "items"),
    "precursors": ("sector", "steps"),
}
CALC = ("asOf", "markups", "cscf", "periods", "factor", "routes", "rules")
CHOICE = ("text", "benchmark", "total", "origin")
TIERS = ("A", "B", "C")  # 출처 대장(sources/registry.json)의 등급
# 줄마다 비어도 되는 칸. 자료 전체에 하나도 없으면 이름이 바뀐 것일 수 있어 알린다
OPTIONAL = {"rules": ("next", "nextDate"), "duties": ("kind", "roles")}
# 바로 반영되는 자료의 원래 줄에 있는 칸. 여기에 없는 칸이 생기면 이름이 바뀐 것일 수 있어 알린다
KNOWN = {
    "prices": {"period", "kind", "label", "from", "to", "published", "value", "raw", "assumed", "firstSeen"},
    "uk": {"period", "from", "to", "rates", "published", "firstSeen"},
}


def settings(choice):
    """설정 파일의 문제"""
    if not isinstance(choice, dict) or not isinstance(choice.get("on"), bool):
        return [("설정", "on이 true나 false가 아님")]
    news = choice.get("news")
    good = (all(isinstance(choice.get(key), list) and choice[key] for key in ("sectors", "rules")) and isinstance(news, dict)
            and isinstance(news.get("limit"), int) and all(isinstance(news.get(key), list) and news[key] for key in ("tiers", "importance", "topics"))
            and isinstance(news.get("moreTiers", {}), dict))
    if not good:
        return [("설정", "sectors, rules, news 가운데 빠졌거나 꼴이 틀린 칸이 있음")]
    named = [("tiers", tier) for tier in news["tiers"]] + [(f"moreTiers의 {code}", tier) for code, tier in news.get("moreTiers", {}).items()]
    return [("설정", f"news.{where}: 등급 {tier!r}은 {', '.join(TIERS)} 가운데 하나가 아님") for where, tier in named if tier not in TIERS]


def lines(name, body):
    """파일의 줄들"""
    if isinstance(body, dict):
        return body.get({"prices": "prices", "uk": "quarters", "news": "items"}.get(name, ""), [])
    return body


def stops(bodies):
    found = [(name, "비어 있음") for name, (body, _) in bodies.items() if name != "calc" and not lines(name, body)]
    found += [(name, "기준일이 날짜가 아님") for name, (_, day) in bodies.items() if not DATE.match(str(day or "")[:10])]
    for name, need in NEED.items():
        lost = collections.Counter(key for row in lines(name, bodies[name][0]) for key in need if row.get(key) in (None, "", [], {}))
        found += [(name, f"'{key}' 칸이 빈 줄 {count}개") for key, count in sorted(lost.items())]
    calc = bodies["calc"][0]
    found += [("calc", f"'{key}' 칸이 비어 있음") for key in CALC if not calc.get(key)]
    lost = {key for good in bodies["goods"][0] for one in good.get("defaults", []) for key in CHOICE if one.get(key) in (None, "", [])}
    lost |= {"benchmark" for good in bodies["goods"][0] for one in good.get("defaults", []) if len(one.get("benchmark") or []) != len(calc.get("periods") or [])}
    return found + [("goods", f"기본값의 '{key}' 칸이 비었거나 틀림") for key in sorted(lost)]


def tells(source, choice):
    """source는 묶음을 만드는 저장소의 자료다: 이름(prices, uk, rules, duties, items) → 줄들, registry → 출처 대장."""
    found = [("rules", f"규제 자료에 없는 번호: {key}") for key in sorted(set(choice["rules"]) - {rule["id"] for rule in source["rules"]})]
    for name, known in KNOWN.items():
        new = sorted({key for row in source[name] for key in row} - known)
        found += [(name, f"처음 보는 칸: {', '.join(new)}. 바뀐 이름인지 보고 rows.py와 check.py를 고칠 것")] if new else []
    for name, keys in OPTIONAL.items():
        lost = [key for key in keys if not any(key in row for row in source[name])]
        found += [(name, f"자료에 하나도 없는 칸: {', '.join(lost)}. 바뀐 이름인지 보고 rows.py와 check.py를 고칠 것")] if lost else []
    known = rows.tiers(source["registry"], choice["news"])
    strange = collections.Counter(item.get("sourceCode") or "(출처의 코드가 없음)" for item in source["items"] if rows.told_about(item, choice["news"]) and item.get("sourceCode") not in known)
    return found + [("news", f"등급을 모르는 출처: {code}, 소식 {count}건. 설정의 moreTiers에 등급을 적을 것") for code, count in sorted(strange.items())]
