"""법령의 문단마다 화면에 그릴 꼴을 정한다: 몇 단계의 항목인지, 번호가 무엇인지, 표의 어느 칸인지, 수식 그림이 어디에 드는지.

원본 HTML에서 읽어 둔 짜임(tools.lawshape)을 조각(tools.laws.segment)의 문단에 옮긴다. 문단의 글과 차례는 바꾸지 않는다(번역이 문단의 글자에 붙어 있다).
짜임이 없는 법령에는 아무것도 붙이지 않는다. 화면은 그런 법령을 문단만 늘어놓아 보여 준다.

조각에 붙이는 것(모두 문단과 같은 차례의 목록이거나 문단 번호를 열쇠로 하는 사전이다)
- shapes: 문단의 꼴. 안내 문서(tools.laws.unit_segment)와 같은 말을 쓴다: p, h1–h9, li, caption, note, formula, th·td:표:줄:칸
  법령에만 있는 꼴은 넷이다: lead(다음 문단의 번호), tail(앞 문단에 붙는 문장 부호), art(새로 넣는 조의 머리), sub(그 조의 이름)
- indents: 글이 시작하는 자리의 단계. 번호는 그 왼쪽에 놓인다
- leads: 문단의 글 맨 앞에 적힌 번호("(a)", "1.", "—"). 화면이 글에서 떼어 왼쪽에 놓는다
- styles: {문단: [[시작, 끝, 꼴]]} 첨자(sub, sup), 기울임(i), 굵게(b), 각주 번호(ref)
- pictures: {문단: [[글자 자리, 파일, 너비, 높이, 혼자 한 줄인지]]}. 혼자 한 줄인 것은 그 문단의 위에 놓고, 나머지는 글 안에 놓는다
- boxes: 개정 법령에서 새로 넣거나 바꾼 글의 범위 [[첫 문단, 끝 문단, 상자의 단계]]
"""
import pathlib
import re

from tools.laws import segment
from tools.lawshape import code, side

NUMBERED = re.compile(r"^(‘?\d+[a-z]{0,2}\.)\s")                                                # 글에 적힌 항의 번호: "1. ", "‘3a. "
INLINE = re.compile(r"^(‘?(?:\([a-z]{1,4}\)|\(\d+[a-z]*\)|[—–•-]))\s")                          # 글에 적힌 호·목의 번호(번호 칸이 따로 없는 문서)
NOTE_MARK = re.compile(r"^(\(\s?\*?\d+\s?\))\s")
FORMULA = re.compile(r"^\([Ee]quation \d+[a-z]?\)[;,.]?$")
TAIL = re.compile(r"^[;,.:’”\"]{1,3}$")                                                          # 문장 부호만 있는 줄
FOLLOWS = re.compile(r"(?:following|as follows|reads|read)\b[^:]*:$", re.I)                      # 뒤에 새 글이 오는 개정 지시
LAST = re.compile(r"^This (?:Regulation|Decision|Directive) shall be binding in its entirety")   # 법령의 맺는말은 항에 딸린 글이 아니다
ROMAN = re.compile(r"^[ivxl]+$")


def _kind_of(mark, before):
    """글에 적힌 번호의 갈래: 숫자, 글자, 로마 숫자, 줄표. (i)는 앞의 번호가 (h)이면 글자다."""
    bare = mark.strip("‘()")
    if not bare or not bare[0].isalnum():
        return "dash"
    if bare[0].isdigit():
        return "number"
    if ROMAN.match(bare) and not (before and len(bare) == 1 and ord(bare) == ord(before) + 1):
        return "roman"
    return "letter"


class Walk:
    """문단을 차례로 지나며 글이 시작하는 단계를 정한다. base는 개정문의 새 글(상자)이 놓인 단계다."""

    def __init__(self, base=0):
        self.base = base
        self.numbered = {}   # {단계: 번호 붙은 항의 묶음}. 그 항에 딸린 문단과 호는 한 단계 더 들여 쓴다
        self.kinds = []      # 글에 적힌 번호의 갈래들(바깥 것부터)
        self.last = ""       # 마지막으로 나온 한 글자 번호

    def reset(self):
        self.numbered, self.kinds, self.last = {}, [], ""

    def step(self, place, lead, listed):
        """이 문단의 단계. listed는 번호가 따로 된 칸에 적혀 있던 항목인지다."""
        depth = max(place["depth"] - self.base, 0)
        if listed and not NUMBERED.match(f"{lead} ") or (listed and depth):
            self.numbered = {at: group for at, group in self.numbered.items() if at < depth}
            self.kinds, self.last = [], ""
            return depth + len(self.numbered)
        for at in [at for at, group in self.numbered.items() if at > depth or (group and group != place["group"])]:
            del self.numbered[at]
        if NUMBERED.match(f"{lead} "):
            self.numbered = {at: group for at, group in self.numbered.items() if at < depth}
            self.numbered[depth] = place["group"]
            self.kinds, self.last = [], ""
            return depth + len(self.numbered)
        if lead:
            kind = _kind_of(lead, self.last)
            self.kinds = self.kinds[:self.kinds.index(kind) + 1] if kind in self.kinds else self.kinds + [kind]
            bare = lead.strip("‘()")
            self.last = bare if len(bare) == 1 else ""
            return depth + len(self.numbered) + len(self.kinds)
        self.kinds, self.last = [], ""
        return depth + len(self.numbered)


def _tables(places):
    """표마다의 성격: {표 번호: "grid" 또는 "formula"}. 수식과 그 번호를 나란히 놓으려고 쓴 표는 표로 그리지 않는다."""
    found = {}
    for text, spot in places:
        if spot["cell"]:
            number = spot["cell"]["table"]
            found[number] = "formula" if FORMULA.match(text) else found.get(number, "grid")
    return found


def _cell_shape(cell, inner, numbers):
    """표의 칸의 꼴: "td:표:줄:칸"에 칸 안의 꼴(li1)과 합쳐진 칸(s칸수x줄수)을 덧붙인다(tools.laws.unit_segment와 같은 꼴)."""
    number = numbers.setdefault(cell["table"], len(numbers) + 1)
    text = f"{'th' if cell['head'] else 'td'}:{number}:{cell['row']}:{cell['column']}"
    if cell["cols"] > 1 or cell["rows"] > 1:
        return f"{text}:{inner}:s{cell['cols']}x{cell['rows']}"
    return f"{text}:{inner}" if inner else text


def _pieces(raw):
    """개정 표시를 뺀 줄의 글자마다 원래 줄에서의 자리. 표시가 없으면 None(자리가 그대로다)."""
    if not segment.INLINE_MARK.search(raw):
        return None
    spots, at = [], 0
    for hit in segment.INLINE_MARK.finditer(raw):
        spots += list(range(at, hit.start())) + [None]
        at = hit.end()
    spots += list(range(at, len(raw)))
    line = segment.INLINE_MARK.sub(" ", raw)
    front = len(line) - len(line.lstrip())
    return spots[front:front + len(line.strip())]


def _spot(at, spots):
    """원래 줄의 글자 자리가 표시를 뺀 줄에서는 몇 번째인지."""
    return at if spots is None else next((index for index, old in enumerate(spots) if old is not None and old >= at), len(spots))


def _range(start, end, spots):
    """원래 줄의 범위를 표시를 뺀 줄의 범위로. 뺀 글자(개정 표시)에만 걸친 범위면 None."""
    if spots is None:
        return [start, end]
    inside = [index for index, old in enumerate(spots) if old is not None and start <= old < end]
    return [inside[0], inside[-1] + 1] if inside else None


def _dress(part, index, at, lines, shape):
    """문단 하나에 첨자와 그림의 자리를 옮긴다. 번호 줄과 이은 문단은 그만큼 뒤로 민다."""
    ahead = 0
    for number in at:
        raw = lines[number].strip()
        spots = _pieces(raw)
        row = number - shape["start"]
        ranges = [(_range(start, end, spots), name) for start, end, name in shape["marks"].get(row, [])]
        styles = [[ahead + found[0], ahead + found[1], name] for found, name in ranges if found]
        pictures = [[ahead + _spot(spot, spots), name, width, height, alone] for line, spot, name, width, height, alone in shape["pictures"] if line == row]
        if styles:
            part["styles"].setdefault(index, []).extend(styles)
        if pictures:
            part["pictures"].setdefault(index, []).extend(pictures)
        ahead += (len(raw) if spots is None else len(spots)) + 1


def _attach(part, lines, shape):
    places = [[code.read(shape["places"][number - shape["start"]]) for number in at] for at in part["at"]]
    part.update({"shapes": [], "indents": [], "leads": [], "boxes": [], "styles": {}, "pictures": {}})
    for index, at in enumerate(part["at"]):
        _dress(part, index, at, lines, shape)
    tables = _tables([(text, spots[-1]) for text, spots in zip(part["blocks"], places)])
    numbers, walk, outer, box = {}, Walk(), None, None
    for index, (text, spots) in enumerate(zip(part["blocks"], places)):
        place = spots[-1]
        listed = len(spots) > 1 and spots[0]["kind"] == "m"
        lead = " ".join(lines[number].strip() for number in part["at"][index][:-1]) if listed else ""
        if lead and not text.startswith(lead + " "):      # 개정 표시가 섞인 번호 줄은 글에 적힌 대로 센다
            lead = text[:len(text) - len(lines[part["at"][index][-1]].strip())].strip() if text.endswith(lines[part["at"][index][-1]].strip()) else ""
        hit = (NUMBERED.match(text) or INLINE.match(text)) if not lead else None
        # 개정문의 새 글: 지시("…을 다음으로 대체한다:") 다음의 따옴표로 시작하는 글부터, 그 지시와 같은 칸에 든 끝까지
        if box and not place["cell"] and (place["depth"] < box["depth"] or (place["depth"] == box["depth"] and (listed or place["kind"] == "m") and not text.startswith("‘"))):
            part["boxes"].append([box["from"], index - 1, box["indent"]])
            walk, box = outer, None
        if not box and index and text.startswith("‘") and FOLLOWS.search(part["blocks"][index - 1]):
            before = places[index - 1][-1]
            box = {"from": index, "depth": before["depth"], "indent": part["indents"][index - 1]}
            outer, walk = walk, Walk(before["depth"])
        shape_name, indent = "p", 0
        if place["cell"] and tables[place["cell"]["table"]] == "grid":
            inner = f"li{place['depth']}" if place["depth"] and place["kind"] != "m" else ("lead" if place["kind"] == "m" else ("note" if place["kind"] == "note" else ""))
            shape_name = _cell_shape(place["cell"], inner, numbers)
        elif FORMULA.match(text):
            shape_name, indent = "formula", walk.step(place, "", False)
        elif place["kind"].startswith("h"):
            walk.reset()
            shape_name = place["kind"]
        elif place["kind"] in ("art", "sub", "cap", "doc"):
            walk.reset()
            shape_name = {"cap": "caption", "doc": "h1"}.get(place["kind"], place["kind"])
        elif place["kind"] == "note":
            hit = NOTE_MARK.match(text)
            shape_name, indent = "note", max(place["depth"] - walk.base, 0)
        elif TAIL.match(text) and index and index not in part["pictures"] and not part["shapes"][-1].startswith(("t", "h", "lead")):
            shape_name, indent = "tail", part["indents"][-1]
        elif place["kind"] == "m":
            shape_name, indent = "lead", walk.step(place, text, True)
        else:
            follows = index and part["shapes"][-1] == "lead"
            lead = lead or (hit.group(1) if hit else "")
            if LAST.match(text):
                walk.reset()
            indent = part["indents"][-1] if follows else walk.step(place, lead, listed)
            shape_name = "li" if lead or follows else "p"
        if place["kind"] == "note" and hit:
            lead = hit.group(1)
        part["shapes"].append(shape_name)
        part["indents"].append(indent)
        part["leads"].append(lead if shape_name in ("li", "note") else "")
    if box:
        part["boxes"].append([box["from"], len(part["blocks"]) - 1, box["indent"]])
    return part


def attach(parts, text_path, text):
    """조각들에 꼴을 붙인다. 짜임을 읽어 두지 않은 법령이면 그대로 돌려준다."""
    shape = side.load(text_path, text)
    if not shape:
        return parts
    lines = text.splitlines()
    return [_attach(part, lines, shape) for part in parts]


def folder(text_path):
    """수식 그림이 든 폴더. 그림이 없는 법령이면 None."""
    path = side.path_of(text_path)
    found = path.with_suffix("") if path else None
    return found if found and pathlib.Path(found).is_dir() else None
