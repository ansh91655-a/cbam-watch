"""규정 원문의 목록 화면(#laws)에 보이는 문서의 구성: 가이던스, 등록부 안내서, 안내 자료를 '법령의 구성'과 같은 그림으로 정리한 자료(data/lawmaps.json)를 사이트에 싣는 꼴로 바꾼다.

자료에는 문서의 id만 적는다. 여기에서 주소(#law-…)로 바꾸고, 다음 두 가지를 챙긴다. 그래서 문서가 늘거나 줄어도 화면에서 빠지거나 끊긴 링크가 생기지 않는다.
- 이제 싣지 않는 문서의 칸은 뺀다(칸이 하나도 남지 않은 묶음도 뺀다)
- 어느 그림에도 아직 없는 문서는 rest에 모은다. 화면은 그림 아래에 따로 보여 준다
법령의 구성은 해설서의 그림(data/handbook.json의 overview.laws)이고, 이 자료에는 그 그림에 없는 법령만 적는다.
"""
from tools.common.jsonio import read_json

SOURCE = "data/lawmaps.json"
HANDBOOK = "data/handbook.json"
LAW_FIGURE = ("overview", "laws")
PREFIX = "#law-"


def _placed(value, known):
    """칸 하나나 그 안의 링크: id를 주소로 바꾼 것. 싣지 않는 문서면 None."""
    if "id" not in value:
        return value
    if value["id"] not in known:
        return None
    return {**{name: one for name, one in value.items() if name != "id"}, "href": PREFIX + value["id"]}


def _items(items, known):
    found = []
    for item in items:
        if "links" in item:
            links = [link for link in (_placed(link, known) for link in item["links"]) if link]
            if links:
                found.append({**item, "links": links})
            continue
        placed = _placed(item, known)
        if placed:
            found.append(placed)
    return found


def ids(figure):
    """그림에 적힌 문서의 id들. 자료의 그림(id)과 해설서의 그림(href) 모두 읽는다."""
    found = set()

    def walk(value):
        if isinstance(value, dict):
            if "id" in value:
                found.add(value["id"])
            if str(value.get("href", "")).startswith(PREFIX):
                found.add(value["href"][len(PREFIX):].split(".")[0])
            for one in value.values():
                walk(one)
        elif isinstance(value, list):
            for one in value:
                walk(one)

    walk(figure)
    return found


def law_figure(handbook):
    """해설서에 실은 '법령의 구성' 그림. 없으면 빈 사전."""
    for chapter in (handbook or {}).get("chapters", []):
        for section in chapter.get("sections", []):
            if (chapter.get("id"), section.get("id")) == LAW_FIGURE:
                return section.get("figure") or {}
    return {}


def build(listings, source=None, handbook=None):
    """사이트에 싣는 자료: {"maps": [{"group", "figure", "rest"}]}. listings는 문서의 목록(id, group, name, official)이다."""
    source = source if source is not None else read_json(SOURCE, {})
    handbook = handbook if handbook is not None else read_json(HANDBOOK, {})
    known = {act["id"] for act in listings}
    made = []
    for entry in source.get("maps", []):
        figure = dict(entry["figure"])
        shown = ids(figure) | (ids(law_figure(handbook)) if entry["group"] == "act" else set())
        if "branches" in figure:
            branches = [{**branch, "items": _items(branch["items"], known)} for branch in figure["branches"]]
            figure["branches"] = [branch for branch in branches if branch["items"]]
        else:
            figure["items"] = _items(figure["items"], known)
        rest = [{"title": act["name"], "text": act["official"], "href": PREFIX + act["id"]} for act in listings if act.get("group", "act") == entry["group"] and act["id"] not in shown]
        made.append({"group": entry["group"], "figure": figure, "rest": rest})
    return {"maps": made}
