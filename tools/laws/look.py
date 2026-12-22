"""문단의 꼴(tools.laws.outline, tools.laws.unit_segment)을 사이트에 싣는 자료로 바꾼다. tools.laws.build가 조각마다 부른다.

조각에 더하는 것은 다음과 같다. 없는 것은 싣지 않는다. 화면은 site/js/laws/의 lines.js와 blocks.js가 그린다.
- shapes, indents, leads, boxes: 문단과 같은 차례의 꼴, 들여쓰기 단계, 번호, 개정문의 새 글 상자
- styles: {문단: {"en": [[시작, 끝, 꼴]], "ko": [...]}} 첨자와 기울임, 각주 번호
- pictures: {문단: [[원문에서의 자리, 국문에서의 자리, 파일, 너비, 높이, 혼자 한 줄인지]]}. 파일은 laws/pictures/<문서>/ 아래에 있다
- does, entries, base, merged: 개정 지시의 종류, 목차에 보일 개정 항목, 고치는 법령의 문서 id(이 사이트에 있을 때), 그 문서가 이 개정까지 담은 통합본인지
- formulas: 그림을 받아 두지 못한 수식의 수(화면이 원문에서 보라고 알린다)
"""
import re

from tools.laws import amend, dress

ITEM = re.compile(r"(?:^|:)li\d*(?::|$)")                       # 목록의 항목. 표의 칸 안에 든 것도 센다
MARKER = re.compile(r"^([•·●○▪■□◦‣–—\-➢✓o]|\(?[0-9]{1,2}[.)]|\(?[a-zA-Z][.)]|\(?[ivxIVX]{1,5}[.)]|\d+(?:\.\d+)+\.?)\s")   # 안내 문서의 항목 번호와 글머리표
FORMULA = re.compile(r"^\([Ee]quation \d+[a-z]?\)[;,.]?$")      # 수식 자리에 남은 번호
DEPTH = re.compile(r"^li(\d+)$")
SYMBOL_MAX = 90                                                # 이보다 좁은 그림은 식이 아니라 기호 하나다(px)


def _leads(part):
    """문단마다의 번호. 번호를 따로 읽어 두지 않은 문서와 표의 칸 안 항목은 글의 첫머리에서 읽는다."""
    known = part.get("leads") or [""] * len(part["blocks"])
    found = []
    for text, shape, lead in zip(part["blocks"], part["shapes"], known):
        hit = MARKER.match(text) if not lead and ITEM.search(shape) else None
        found.append(lead or (hit.group(1) if hit else ""))
    return found


def _indents(part, leads):
    """문단마다의 들여쓰기 단계. 안내 문서는 목록의 단이 곧 단계다.

    안내 문서의 PDF에는 번호 붙은 항목("2.")에 딸린 글머리표가 같은 단으로 적힌 곳이 많다. 그런 글머리표는 한 단계 더 들여 쓴다.
    딸린 것으로 보는 것은 그 번호 항목의 뒤부터 다음 번호나 제목, 또는 목록을 새로 여는 문단(쌍점으로 끝나는 문단)이 나올 때까지다.
    """
    if part.get("indents"):
        return part["indents"]
    found, under = [], 0            # under: 딸린 글머리표를 더 들여 쓸 번호 항목의 단(없으면 0)
    for text, shape, lead in zip(part["blocks"], part["shapes"], leads):
        hit = DEPTH.match(shape)
        depth = int(hit.group(1)) if hit else 0
        if not hit:
            under = 0 if shape.startswith("h") or text.rstrip().endswith(":") else under
        elif lead[:-1].strip("(").isalnum():
            under = depth
        found.append(depth + 1 if hit and under and depth >= under and not lead[:-1].strip("(").isalnum() else depth)
    return found


def _styles(part, blocks, leads):
    found = {}
    for index, rows in part.get("styles", {}).items():
        english, korean = blocks[index]
        both = {"en": rows, "ko": dress.styles(english, korean, rows, leads[index]) if korean != english else []}
        found[str(index)] = {name: value for name, value in both.items() if value}
    return found


def _inline(rows, text):
    """따로 한 줄에 놓였지만 뒤의 글("is the mass-threshold …")의 주어인 작은 기호는 글 안에 드는 것으로 본다."""
    return [[*row[:4], 0] if row[4] and row[2] <= SYMBOL_MAX and text[:1].islower() else row for row in rows]


def _pictures(part, blocks, leads):
    found = {}
    for index, rows in part.get("pictures", {}).items():
        english, korean = blocks[index]
        rows = _inline(rows, english)
        spots = [row[0] for row in rows] if korean == english else dress.pictures(english, korean, rows, leads[index]) or [0] * len(rows)
        found[str(index)] = [[row[0], spot, *row[1:]] for row, spot in zip(rows, spots)]
    return found


def public(part, blocks, homes=None, number=""):
    """조각 하나에 더할 값들. blocks는 병기까지 마친 [[원문, 국문]]이다.

    homes는 {"2023/956": {"id": 문서 id, "parts": {조각 id}, "holds": 통합본에 들어 있는 개정 법령의 번호들}}, number는 이 법령의 번호("2025/2083")다."""
    row = {}
    if part.get("shapes") and any(shape != "p" for shape in part["shapes"]):
        leads = _leads(part)
        indents = _indents(part, leads)
        row["shapes"] = part["shapes"]
        for name, value in (("indents", indents), ("leads", leads)):
            if any(value):
                row[name] = value
        for name, value in (("boxes", part.get("boxes")), ("styles", _styles(part, blocks, leads)), ("pictures", _pictures(part, blocks, leads))):
            if value:
                row[name] = value
        row.update(_amends(part, homes or {}, number))
    lost = sum(1 for index, text in enumerate(part["blocks"]) if FORMULA.match(text) and index not in part.get("pictures", {}))
    if lost:
        row["formulas"] = lost
    return row


def _amends(part, homes, number):
    found = amend.read(part) if "boxes" in part else None
    if not found:
        return {}
    home = homes.get(found["law"], {})
    places = home.get("parts", set())
    row = {"does": {str(index): name for index, name in found["does"].items()}, "base": home.get("id", ""), "merged": bool(number) and number in home.get("holds", set())}
    if found["entries"]:
        row["entries"] = [{"at": entry["at"], "no": entry["no"], "name": entry["name"], **({"part": entry["part"]} if entry["part"] in places else {})} for entry in found["entries"]]
    return {name: value for name, value in row.items() if value}
