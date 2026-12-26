"""묶음의 파일마다 무엇을 어떤 칸으로 싣는지 정한다. 여기에 적힌 칸이 홈페이지와 약속한 v1의 꼴이다."""
import hashlib
import json

from tools.publish import merge

PRICE_KEYS = ("period", "kind", "label", "from", "to", "published", "value")
UPCOMING_KEYS = ("period", "kind", "label", "from", "to", "published")
REVISION_KEYS = ("period", "was", "now", "at")
DUTY_KEYS = ("id", "date", "scheme", "kind", "title", "who", "basis", "link", "roles")
RULE_KEYS = ("id", "name", "official", "stage", "summary", "status", "next", "nextDate")
BY_LAW = "current"          # CBAM 계수의 길 가운데 시행 중인 법령의 것(data/factor.json의 paths)
ABOUT_RATES = "요율: "      # 영국 자료의 읽지 못한 까닭 가운데 요율에 관한 것의 앞말(tools/ukcalc/run.py)


def _pick(row, keys):
    return {key: row[key] for key in keys if key in row}


def prices(book):
    """인증서 가격. assumed는 기간을 추정했으면 true다. 2027년부터의 주간 가격은 published가 비어 있거나 kind가 range(기간이 고르지 않은 줄)일 수 있다."""
    return {"source": _pick(book.get("source", {}), ("name", "url")), "unit": book.get("unit", ""), "updated": book.get("updated", ""),
            "prices": [_pick(row, PRICE_KEYS) | {"assumed": bool(row.get("assumed"))} for row in book.get("prices", [])],
            "upcoming": [_pick(row, UPCOMING_KEYS) for row in book.get("upcoming", [])],
            "revisions": [_pick(row, REVISION_KEYS) for row in book.get("revisions", [])], "unparsed": [str(row) for row in book.get("unparsed", [])]}


def goods(book, sectors):
    """품목마다 부문, 벤치마크(b), 기본값의 목록(defaults).

    기본값이 둘인 품목(백색과 회색의 클링커, 시멘트)은 둘 다 싣고 방문자가 고른다. benchmark는 calc.json의 periods 차례대로 적은 값이다.
    origin은 대한민국 표의 값(kr)인지 그 밖의 나라 표의 값(other)인지다.
    """
    def choice(one):
        row = book["rows"][one["row"]]
        return {"text": row["text"], "route": one["route"], "benchmark": one["benchmark"], "total": row["total"], "direct": row["direct"], "indirect": row["indirect"], "origin": row["origin"]}
    return [{"code": good["code"], "text": good["text"], "sector": good["sector"], "b": good["b"], "defaults": [choice(one) for one in good["defaults"]]}
            for good in book["goods"] if good["sector"] in sectors]


def rates(terms, factor):
    """마크업, 부문 간 보정계수, 벤치마크의 연도 구간, CBAM 계수(시행 중인 법령의 값), 생산경로의 이름. rules는 값이 적히지 않은 해에 무엇을 쓰는지다."""
    law = next(path for path in factor["paths"] if path["key"] == BY_LAW)
    return {"asOf": terms["asOf"], "markups": [_pick(one, ("sectors", "values")) for one in terms["markups"]], "cscf": terms["cscf"]["values"],
            "periods": [_pick(one, ("from", "to")) for one in terms["periods"]], "factor": law["values"], "routes": {one["key"]: one["name"] for one in terms["routes"]},
            "rules": {"markups": "값이 없는 해에는 앞선 해의 값을 쓴다", "cscf": "값이 없는 해에는 100을 쓴다", "benchmark": "마지막 구간 뒤의 해에는 마지막 구간의 값을 쓴다"}}


def uk(book, values):
    """영국의 분기별 요율. 고친 기록과 읽지 못한 까닭은 요율에 관한 것만 싣는다(기본값과 환율은 이 묶음에 없다)."""
    return {"updated": book.get("ratesUpdated", ""), "link": book.get("pages", {}).get("rates", ""), "quarters": book.get("quarters", []),
            "revisions": [_pick(row, REVISION_KEYS) for row in values.get("revisions", []) if row.get("what") == "rates"],
            "unparsed": [why.removeprefix(ABOUT_RATES) for why in values.get("unparsed", []) if why.startswith(ABOUT_RATES)]}


def duties(book):
    return [_pick(one, DUTY_KEYS) for one in book["duties"]]


def rules(body, wanted):
    found = {rule["id"]: rule for rule in body.get("regulations", [])}
    return [_pick(found[key], RULE_KEYS) | {"link": found[key]["links"][0]["url"]} for key in wanted if key in found and found[key].get("links")]


def tiers(registry, choice):
    """출처의 등급. 대장에 없는 출처는 설정의 moreTiers에 적은 등급을 쓴다."""
    return {source["code"]: source.get("tier") for source in registry.get("sources", [])} | choice.get("moreTiers", {})


def told_about(item, choice):
    """고른 주제와 중요도의 소식인가(출처의 등급은 보지 않는다). 한 줄 소식(brief)과 내린 소식은 싣지 않는다."""
    return bool(not item.get("brief") and not item.get("withdrawn") and item.get("importance") in choice["importance"] and item.get("topic") in choice["topics"] and day_of(item))


def day_of(item):
    """게시일. 원문에 게시일이 없으면 이 사이트에 실은 날"""
    return item.get("published") or item.get("listed") or ""


def print_of(item):
    """소식의 지문. 홈페이지에 옮긴 뒤 다시 확인해야 하는 것(제목, 요약, 링크, 날짜, 중요도)이 바뀌면 달라진다. 출처의 이름과 주제의 나눔은 넣지 않는다(이름을 다듬을 때마다 모두 달라진다)."""
    told = [str(item.get(key) or "") for key in ("title", "summary", "link", "importance")] + [day_of(item)]
    return hashlib.sha256(json.dumps(told, ensure_ascii=False).encode("utf-8")).hexdigest()[:12]


def news(items, choice, tier_of, merged=()):
    """등급이 맞는 출처의 새 소식과, 내린 소식의 번호. merged는 다른 소식과 하나로 묶은 기록(data/merged.json)이다.

    dated는 date가 원문의 게시일(published)인지 이 사이트에 실은 날(listed)인지다. revised는 글을 고친 날이다.
    prints는 이 사이트에 있는 모든 소식의 지문(번호 → 지문)이다. 목록에서 밀려났거나 중요도를 낮춘 소식, 고친 날을 적지 않고 고친 소식도 여기에서 드러난다.
    홈페이지는 소식을 옮길 때 지문을 함께 적어 두고, withdrawn에 있는 소식은 내리고, 지문이 달라졌거나 없어진 소식은 다시 확인한다. 어느 쪽도 아닌데 목록에서 사라진 소식은 새 소식에 밀려났거나 고르는 기준(주제, 출처의 등급)에서 벗어난 것이며, 글은 그대로다.
    withdrawn의 into는 하나로 묶고 남긴 소식의 번호다. 요약을 내린 소식에는 없다.
    """
    fits = [item for item in items if told_about(item, choice) and tier_of.get(item.get("sourceCode")) in choice["tiers"]]
    newest = sorted(fits, key=lambda item: (day_of(item), item["id"]), reverse=True)[:choice["limit"]]
    gone = [{"id": item["id"], "at": str(item["withdrawn"].get("at", ""))[:10]} for item in items if isinstance(item.get("withdrawn"), dict)]
    here = {item["id"] for item in items}
    kept = merge.moved(merged, here)
    gone += [{"id": row["id"], "at": str(row.get("at", ""))[:10]} | ({"into": kept[row["id"]]} if row["id"] in kept else {}) for row in merged if row["id"] not in here]  # 묶었다가 되살린 소식은 내린 것이 아니다
    return {"items": [{"id": item["id"], "date": day_of(item), "dated": "published" if item.get("published") else "listed", "revised": item.get("revised", ""), "title": item["title"], "summary": item["summary"],
                       "topic": item["topic"], "importance": item["importance"], "source": item.get("sourceName", ""), "link": item["link"]} for item in newest],
            "withdrawn": sorted(gone, key=lambda one: (one["at"], one["id"]), reverse=True), "prints": {item["id"]: print_of(item) for item in items if not item.get("withdrawn")}}


def checklist(body, sectors):
    groups = []
    for group in body.get("groups", []):
        items = [{"title": item["title"], "text": item["text"], "sheets": item["sheets"], "sectors": item.get("sectors", list(sectors))}
                 for item in group["items"] if set(item.get("sectors", sectors)) & set(sectors)]
        groups.append({"title": group["title"], "items": items})
    return groups


def precursors(body, sectors):
    return [_pick(one, ("sector", "steps")) for one in body.get("sectors", []) if one["sector"] in sectors]
