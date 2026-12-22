"""공유용 쪽을 만들 화면의 목록: 주소(route), 제목(title), 한 줄 설명(text), 그림의 이름(picture).

글은 모두 이미 사이트에 실린 자료에서 가져온다(새로 짓는 말은 '현재 단계'처럼 자리를 알리는 말뿐이다). 메뉴의 말은 sources/share.json에 있다.
"""
import re

LIMIT = 110          # 설명의 길이. 카카오톡은 두 줄 안팎만 보여 준다
ROUTE = re.compile(r"^[a-z]+(-[A-Za-z0-9][A-Za-z0-9-]*)?$")
END = re.compile(r"(?<=[가-힣]다\.)\s+")


def shorten(text, limit=LIMIT):
    """설명을 limit 글자 안으로 줄인다: 문장 끝에서 자르고, 첫 문장이 이미 길면 낱말 사이에서 잘라 …를 붙인다."""
    text = " ".join(str(text or "").split())
    if len(text) <= limit:
        return text
    kept = ""
    for sentence in END.split(text):
        longer = f"{kept} {sentence}".strip()
        if len(longer) > limit:
            break
        kept = longer
    if kept:
        return kept
    cut = text[:limit - 1]
    return cut[:cut.rfind(" ")].rstrip(" ,.·") + "…" if " " in cut else cut + "…"


def news(items, book, topics):
    """소식마다의 쪽(요약 화면이 있는 것만). 주제마다의 쪽도 함께 만든다."""
    names = {topic["code"]: topic for topic in topics}
    pick = lambda code: book["topics"].get(code, book["default"])
    rows = [{"route": f"news-{code}", "title": f"CBAM 소식: {topic['name']}", "text": shorten(topic.get("about")), "picture": pick(code)} for code, topic in names.items()]
    for item in items:
        if item.get("withdrawn") or item.get("brief") or not item.get("id"):
            continue
        name = names.get(item.get("topic"), {}).get("name", "소식")
        rows.append({"route": f"item-{item['id']}", "title": item["title"], "text": shorten(item.get("summary")) or f"CBAM 소식: {name}", "picture": pick(item.get("topic"))})
    return rows


def regulations(rules, book):
    """규제마다, 규제의 묶음마다"""
    pick = lambda code: book["groups"].get(code, "rules")
    rows = [{"route": f"rules-{group['code']}", "title": f"CBAM 규제: {group['name']}", "text": shorten(group.get("about")), "picture": pick(group["code"])} for group in rules.get("groups", [])]
    for rule in rules.get("regulations", []):
        rows.append({"route": f"rules-{rule['id']}", "title": rule["name"], "text": shorten(f"현재 단계: {rule['stage']}. {rule.get('status', '')}"), "picture": pick(rule.get("group"))})
    return rows


def handbook(guide, known):
    """해설서의 장마다. 장의 그림이 없으면 해설서의 그림을 쓴다"""
    rows = []
    for number, chapter in enumerate((guide or {}).get("chapters", []), 1):
        key = f"handbook-{chapter['id']}"
        rows.append({"route": key, "title": f"CBAM 해설서 {number}장: {chapter['title']}", "text": shorten(chapter.get("lead")), "picture": key if key in known else "handbook"})
    return rows


def laws(acts, book, known):
    """규정 원문의 문서마다. 한 부문만 다루는 문서는 그 부문의 그림을 쓴다"""
    rows = []
    for act in acts:
        sector = re.sub(r"^(fact|imp|faq)-", "", act["id"])
        own = f"sector-{sector}"
        kind = "act" if act.get("group") == "act" else "other"
        official = act.get("official") or ""
        rows.append({"route": f"law-{act['id']}", "title": act["name"], "text": shorten(f"{official}. 원문과 국문 번역을 문단별로 나란히 제공합니다." if official else "원문과 국문 번역을 문단별로 나란히 제공합니다."),
                     "picture": own if own in known else book["laws"][kind]})
    return rows


def collect(book, items, rules, guide, acts, sectors, uses, topics):
    """쪽을 만들 화면 전부. 주소가 파일 이름으로 쓸 수 없는 꼴이면 만들지 않는다(그 화면은 메뉴의 쪽으로 보낸다)."""
    known = {one["key"] for one in book["pictures"]}
    rows = [dict(one) for one in book["screens"]]
    rows += news(items, book, topics) + regulations(rules, book) + handbook(guide, known) + laws(acts, book, known)
    rows += [{"route": f"sector-{one['key']}", "title": f"CBAM 부문별 정보: {one['name']}", "text": f"{one['name']} 부문의 CBAM 대상 품목, 안내 문서, 기본값, 의무 일정, 소식을 한곳에 모았습니다.",
              "picture": f"sector-{one['key']}" if f"sector-{one['key']}" in known else "sector"} for one in sectors]
    rows += [{"route": f"toolkit-{one['code']}", "title": f"기업 활용 자료: {one['name']}", "text": shorten(f"{one['about']}입니다."), "picture": "toolkit"} for one in uses]
    seen, kept = set(), []
    for row in rows:
        if ROUTE.match(row["route"]) and row["route"] not in seen:
            seen.add(row["route"])
            kept.append(row)
    return kept
