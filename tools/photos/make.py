"""사진 파일 만들기: sources/photos.json의 사진을 받아 쓰임새마다 잘라 site/assets/photos에 넣는다.

쓰는 법: python3 -m tools.photos.make [사진 id…]   (id를 적지 않으면 모두)

사진은 자르고 줄이기만 한다. 색을 바꾸거나 무엇을 더하고 지우지 않고, 좌우를 뒤집지도 않는다(실제 사진임을 지키기 위해서다).
짙은 남색으로 가라앉히는 일은 화면의 꾸밈(site/css/photo.css)이 사진 위에 면을 덮어서 한다.
"""
import io
import json
import sys
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
BOOK = ROOT / "sources" / "photos.json"
OUT = ROOT / "site" / "assets" / "photos"
# 쓰임새: 이름 → (너비, 높이). hero는 첫 화면의 큰 머리, band는 화면 머리 띠, card는 부문·장·길잡이의 칸
SHAPES = {"hero": (2000, 840), "tall": (900, 760), "band": (1500, 480), "card": (720, 450)}
QUALITY = 74
WIDTH = 3000   # 원본에서 받아 오는 너비


def cut(picture, size, focus, zoom=1.0):
    """focus(가로, 세로: 0~1)를 가운데에 두고 size의 비율로 잘라 줄인다. zoom이 크면 더 좁게 자른다."""
    width, height = picture.size
    ratio = size[0] / size[1]
    w, h = (width, width / ratio) if width / height < ratio else (height * ratio, height)
    w, h = w / zoom, h / zoom
    left = min(max(focus[0] * width - w / 2, 0), width - w)
    top = min(max(focus[1] * height - h / 2, 0), height - h)
    return picture.crop((round(left), round(top), round(left + w), round(top + h))).resize(size, Image.LANCZOS)


def fetch(url):
    with urllib.request.urlopen(f"{url}?w={WIDTH}&q=85&fm=jpg", timeout=90) as answer:
        return Image.open(io.BytesIO(answer.read())).convert("RGB")


def main(wanted):
    book = json.loads(BOOK.read_text(encoding="utf-8"))["photos"]
    OUT.mkdir(parents=True, exist_ok=True)
    for one in book:
        if wanted and one["id"] not in wanted:
            continue
        picture = fetch(one["file"])
        for shape, spot in one["cuts"].items():
            target = OUT / f"{one['id']}-{shape}.webp"
            cut(picture, SHAPES[shape], spot[:2], spot[2] if len(spot) > 2 else 1.0).save(target, "WEBP", quality=QUALITY, method=6)
            print(target.name, target.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main(set(sys.argv[1:]))
