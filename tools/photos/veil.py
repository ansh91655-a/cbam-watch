"""사진 위에 놓이는 글자가 읽히는지 셈한다: 첫 화면의 큰 머리(site/css/hero.css)와 화면 머리 띠(site/css/photo.css)는 사진 위에 남색 면을 덮고 흰 글씨를 놓는다.

브라우저의 자동 검사는 사진을 보지 못한다(바탕색만 본다). 그래서 실제 사진 파일을 화면에 놓이는 대로 잘라 꾸밈 파일의 면을 덮어 보고,
글씨가 놓이는 자리마다 가장 밝은 칸에서의 대비를 여기에서 직접 셈한다. 셈은 tools/art/glass.py의 것을 쓴다.

    python3 -m tools.photos.veil        자리마다 가장 낮은 대비를 찍는다
"""
import json
import math
import re
from pathlib import Path

from PIL import Image

from tools.art import glass
from tools.photos.shapes import wanted

FILES = Path("site/assets/photos")
BOOK = Path("sources/photos.json")
SHEETS = {"hero": Path("site/css/hero.css"), "band": Path("site/css/photo.css")}
SMALL, LARGE = 4.5, 3.0   # 본문 글자와 큰 글자(24px부터)의 대비 기준(WCAG AA)
CELL = 10                  # 글자 획의 굵기만 한 칸으로 뭉뚱그려 본다(점 하나의 밝기는 글자를 가리지 않는다)
SIDE = 20                  # 본문의 옆 여백(layout.css)
ZOOM = {"hero": 1.09, "band": 1.0}   # 첫 화면의 사진은 머무는 동안 이만큼까지 당겨진다(hero.css의 drift)


def content(width, css=Path("site/css")):
    """그 너비의 화면에서 본문이 차지하는 너비(옆 여백을 뺀 것). 기본은 tokens.css, 넓은 화면의 단계는 layout.css의 --maxw다."""
    most = int(re.search(r"--maxw: (\d+)px", (css / "tokens.css").read_text(encoding="utf-8")).group(1))
    for start, wider in re.findall(r"@media \(min-width: (\d+)px\) \{ :root \{ --maxw: (\d+)px", (css / "layout.css").read_text(encoding="utf-8")):
        most = int(wider) if width >= int(start) else most
    return min(width, most) - 2 * SIDE


# 화면의 크기마다: 쓰는 사진의 꼴, 좁은 화면의 규칙인지, 글씨의 자리 [(이름, 기준, (왼쪽, 위, 오른쪽, 아래), 한 겹 더 덮는 면의 짙기)].
# 가로는 본문의 왼쪽 끝부터의 px(None이면 본문의 오른쪽 끝까지), 세로는 화면 높이에 대한 비율이다.
def _hero(width):
    """넓은 화면의 첫 화면: 제목의 너비는 글자 크기(5.3vw, 78px까지)를 따라 늘고, 장면의 글은 화면의 52%와 620px 가운데 좁은 쪽까지다(hero.css)."""
    return [("제목", LARGE, (0, 0.30, min(630, round(0.43 * width)), 0.66)), ("장면의 글", SMALL, (0, 0.52, min(620, round(0.52 * width)), 0.82)), ("장면의 단추", SMALL, (0, 0.80, None, 0.94))]


# 머리 띠의 탭 줄에는 띠의 면 위에 한 겹이 더 놓인다(layout.css의 .band-tabs). 그 짙기를 꾸밈 파일에서 읽는다
TAB = float(re.search(r"\.band-tabs \{[^}]*background: rgb\([\d ]+ / ([\d.]+)\)", Path("site/css/layout.css").read_text(encoding="utf-8")).group(1))
TABS = ("탭", SMALL, (0, 0.85, None, 1), TAB)
HERO_PHONE = [("모든 글", SMALL, (0, 0.38, None, 0.94))]
PLACES = {
    "hero": [((width, height), "hero", False, _hero(width)) for width, height in ((1024, 768), (1440, 900), (1920, 1080))]
    + [((width, height), "herobig", False, _hero(width)) for width, height in ((1707, 860), (2048, 1010), (2506, 947), (2560, 1080), (3840, 1080))]   # 큰 화면(photo/size.js의 BIG)
    + [((768, 860), "hero", True, HERO_PHONE), ((390, 844), "tall", True, HERO_PHONE), ((360, 740), "tall", True, HERO_PHONE)],
    "band": [((width, 349), shape, False, [("제목과 설명", SMALL, (0, 0.1, round(0.62 * content(width)), 0.84)), TABS]) for width, shape in ((1024, "band"), (1440, "band"), (1920, "band"), (1280, "bandbig"), (1920, "bandbig"), (2560, "bandbig"), (3840, "bandbig"))]
    + [((768, 300), "band", True, [("모든 글", SMALL, (0, 0, None, 1)), TABS]), ((390, 330), "narrow", True, [("모든 글", SMALL, (0, 0, None, 1)), TABS])],
}


def layers(rule, veil):
    """덮는 면들: [(각도, [(자리 0~1, (r, g, b, a))…])]. 앞에 적힌 것이 위에 놓인다."""
    found = []
    for body in re.findall(r"linear-gradient\(((?:[^()]|\((?:[^()]|\([^()]*\))*\))*)\)", rule):
        angle, *stops = [part.strip() for part in re.split(r",\s*(?![^(]*\))", body)]
        read = []
        for stop in stops:
            alpha = re.match(r"rgb\(var\(--photo-veil\) / ([\d.]+)\)", stop)
            if not alpha and not stop.startswith("transparent"):
                raise ValueError(f"읽지 못하는 면: {stop}")
            place = re.search(r"([\d.]+)%$", stop)
            read.append([float(place.group(1)) / 100 if place else None, veil + (float(alpha.group(1)) if alpha else 0.0,)])
        read[0][0] = 0.0 if read[0][0] is None else read[0][0]
        read[-1][0] = 1.0 if read[-1][0] is None else read[-1][0]
        if any(place is None for place, _ in read):
            raise ValueError(f"가운데의 면에는 자리(%)를 적어야 한다: {body}")
        found.append((float(re.fullmatch(r"([\d.]+)deg", angle).group(1)), read))
    if not found:
        raise ValueError("덮는 면이 없음")
    return found


def alpha_at(layer, width, height, x, y):
    """(x, y)에서 그 면의 짙기. 각도의 뜻은 CSS와 같다(90deg는 왼쪽에서 오른쪽, 180deg는 위에서 아래)."""
    angle, stops = layer
    turn = math.radians(angle)
    length = abs(width * math.sin(turn)) + abs(height * math.cos(turn))
    at = ((x - width / 2) * math.sin(turn) - (y - height / 2) * math.cos(turn)) / length + 0.5
    if at <= stops[0][0]:
        return stops[0][1][3]
    for (before, first), (after, second) in zip(stops, stops[1:]):
        if at <= after:
            return first[3] + (second[3] - first[3]) * (at - before) / ((after - before) or 1)
    return stops[-1][1][3]


def rule_of(place, narrow, style):
    """그 자리를 덮는 면의 규칙(좁은 화면이면 @media 안의 것)."""
    name = {"hero": r"\.scenes::after", "band": r"\.band-photo::after"}[place]
    wide, phone = [], []
    for match in re.finditer(r"([^\n]*)" + name + r" \{([^}]*)\}", style):
        inside = "@media" in match.group(1) or style[:match.start()].rfind("\n@media (max-width") > style[:match.start()].rfind("\n}")
        (phone if inside else wide).append(match.group(2))
    return (phone if narrow else wide)[0]


def focus(place, style):
    """사진에서 화면에 남기는 자리(object-position)."""
    spot = re.search(r"\.scene img \{ object-position: ([\d.]+)% ([\d.]+)%", style) if place == "hero" else None
    return (float(spot.group(1)) / 100, float(spot.group(2)) / 100) if spot else (0.5, 0.5)


def shown(path, size, spot, zoom):
    """화면에 놓이는 대로(object-fit: cover) 자른 사진을 CELL만 한 칸으로 줄인 것."""
    with Image.open(path) as picture:
        scale = max(size[0] / picture.width, size[1] / picture.height)
        w, h = size[0] / scale, size[1] / scale
        left, top = (picture.width - w) * spot[0], (picture.height - h) * spot[1]
        left, top, w, h = left + (w - w / zoom) / 2, top + (h - h / zoom) / 2, w / zoom, h / zoom
        return picture.convert("RGB").resize((round(size[0] / CELL), round(size[1] / CELL)), Image.BOX, box=(left, top, left + w, top + h))


def photos(shape):
    return [one["id"] for one in json.loads(BOOK.read_text(encoding="utf-8"))["photos"] if shape in dict(wanted(one))]


def covered(cover, size, across, down, more=0.0):
    """글씨의 자리에 드는 칸마다 (가로 칸, 세로 칸, 덮은 면을 모두 겹친 짙기). more는 그 자리에만 한 겹 더 덮는 면의 짙기다. 면의 색이 모두 같으므로 하나로 셈한다."""
    found = []
    for x in range(int(across[0] / CELL), min(round(size[0] / CELL), int(across[1] / CELL))):
        for y in range(int(down[0] * size[1] / CELL), min(round(size[1] / CELL), int(down[1] * size[1] / CELL))):
            found.append((x, y, 1 - (1 - more) * math.prod(1 - alpha_at(layer, *size, (x + 0.5) * CELL, (y + 0.5) * CELL) for layer in cover)))
    return found


def lowest(place, style):
    """그 자리에 놓이는 모든 사진에서, 글씨의 자리마다 가장 낮은 대비: [(대비, 기준, 화면의 너비, 자리의 이름, 사진)]."""
    veil = tuple(float(part) for part in glass.tokens("navy")["--photo-veil"].split())
    ink = glass.color(re.search(r"--on-deep-2: (#[0-9a-f]{6})", style).group(1))
    found = []
    for size, shape, narrow, zones in PLACES[place]:
        cover = layers(rule_of(place, narrow, style), veil)
        inner = content(size[0])
        start = (size[0] - inner) / 2
        cells = [covered(cover, size, (start + left, start + (inner if right is None else min(right, inner))), (top, bottom), *more) for _, _, (left, top, right, bottom), *more in zones]
        for one in photos(shape):
            for zoom in sorted({1.0, ZOOM[place]}):
                small = shown(FILES / f"{one}-{shape}.webp", size, focus(place, style), zoom).load()
                for (name, need, *_), spots in zip(zones, cells):
                    grounds = {tuple(round(light + (dark - light) * alpha) for light, dark in zip(small[x, y], veil)) for x, y, alpha in spots}
                    found.append((min(glass.contrast(ink, ground) for ground in grounds), need, size[0], name, one))
    return found


if __name__ == "__main__":
    for kind, sheet in SHEETS.items():
        rows = lowest(kind, sheet.read_text(encoding="utf-8"))
        for key in dict.fromkeys(row[2:4] for row in rows):
            value, need, width, name, photo = min(row for row in rows if row[2:4] == key)
            print(f"{kind} {width}px {name}: {value:.2f} (기준 {need}) {photo}")
