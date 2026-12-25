"""사진 위에 놓이는 글자가 읽히는지 셈한다: 좁은 화면에서는 사진이 글자 뒤 전체에 깔리므로, 사진을 덮는 면(site/css/photo.css)이 충분히 짙어야 한다.

브라우저의 자동 검사는 사진을 보지 못한다(바탕색만 본다). 그래서 실제 사진 파일에서 가장 밝은 곳과 어두운 곳을 찾아,
덮는 면이 가장 옅은 자리에서의 대비를 여기에서 직접 셈한다. 셈은 tools/art/glass.py의 것을 쓴다.

    python3 -m tools.photos.veil        색 변형과 자리마다 가장 낮은 대비를 찍는다
"""
import json
import re
from pathlib import Path

from PIL import Image

from tools.art import glass

STYLE = Path("site/css/photo.css")
FILES = Path("site/assets/photos")
BOOK = Path("sources/photos.json")
TEXT = ("--on-deep", "--on-deep-2")   # 사진 위의 글자가 쓰는 색. 더 흐린 --on-deep-3은 사진 위에서 쓰지 않는다
CELL = 12    # 글자 획의 굵기만 한 칸으로 뭉뚱그려 본다(점 하나의 밝기는 글자를 가리지 않는다)
# 자리마다: 꾸밈의 선택자, 좁은 화면에서 그 자리가 쓰는 사진의 꼴(첫 화면은 너비 700px까지 tall, 그 위로 900px까지 hero)
PLACES = {"hero": (".hero-photo::after", ("tall", "hero")), "band": (".band-photo::after", ("band",))}


def thinnest(place, style):
    """좁은 화면의 규칙에서, 그 자리를 덮는 면의 가장 옅은 정도."""
    narrow = "".join(re.findall(r"@media \(max-width: (?:900|1023)px\) \{\n(.*?)\n\}", style, re.S))
    rule = re.search(re.escape(PLACES[place][0]) + r" \{([^}]*)\}", narrow).group(1)
    return min(float(value) for value in re.findall(r"var\(--photo-veil\) / ([\d.]+)\)", rule))


def extremes(path):
    """사진에서 가장 밝은 칸과 가장 어두운 칸의 빛깔."""
    with Image.open(path) as picture:
        small = picture.convert("RGB").resize((picture.width // CELL, picture.height // CELL), Image.BOX)
    cells = [small.getpixel((x, y)) for x in range(small.width) for y in range(small.height)]
    ranked = sorted(cells, key=glass.luminance)
    return ranked[0], ranked[-1]


def lowest(place, variant, style):
    """그 자리에 놓이는 모든 사진에서의 가장 낮은 대비: {글자 색 이름: (대비, 사진)}."""
    values, shapes, alpha = glass.tokens(variant), PLACES[place][1], thinnest(place, style)
    veil = tuple(float(part) for part in values["--photo-veil"].split()) + (alpha,)
    found = {}
    for one in json.loads(BOOK.read_text(encoding="utf-8"))["photos"]:
        for cell in (cell for shape in shapes if shape in one["cuts"] for cell in extremes(FILES / f"{one['id']}-{shape}.webp")):
            ground = glass.over(veil, cell)
            for name in TEXT:
                value = glass.contrast(glass.color(values[name]), ground)
                if name not in found or value < found[name][0]:
                    found[name] = (value, one["id"])
    return found


if __name__ == "__main__":
    css = STYLE.read_text(encoding="utf-8")
    for kind in PLACES:
        for theme in glass.VARIANTS:
            print(kind, theme, {name: f"{value:.2f} ({photo})" for name, (value, photo) in lowest(kind, theme, css).items()})
