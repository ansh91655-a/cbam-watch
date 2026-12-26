"""사진 파일 만들기: sources/photos.json의 사진을 받아 쓰임새마다 잘라 site/assets/photos에 넣는다.

쓰는 법: python3 -m tools.photos.make [사진 id…] [--shape 쓰임새]   (id를 적지 않으면 모든 사진, 쓰임새를 적지 않으면 모든 쓰임새)
만든 파일은 표(sources/photos-made.json, made.py)에 적고, 더는 쓰지 않는 파일은 지운다.

사진은 자르고 줄이기만 한다. 색을 바꾸거나 무엇을 더하고 지우지 않고, 좌우를 뒤집지도 않는다(실제 사진임을 지키기 위해서다).
짙은 남색으로 가라앉히는 일은 화면의 꾸밈(site/css/photo.css)이 사진 위에 면을 덮어서 한다.
"""
import argparse
import io
import json
import urllib.request
from pathlib import Path

from PIL import Image

from tools.photos import made
from tools.photos.shapes import MIDDLE, QUALITY, SHAPES, WIDTH, wanted

ROOT = Path(__file__).resolve().parents[2]
BOOK = ROOT / "sources" / "photos.json"
OUT = ROOT / "site" / "assets" / "photos"


def cut(picture, size, focus, zoom=1.0):
    """focus(가로, 세로: 0~1)를 가운데에 두고 size의 비율로 잘라 줄인다. zoom이 크면 더 좁게 자른다. 잘라 낸 자리가 size보다 작으면 늘려야 해서 흐려지므로 멈춘다."""
    width, height = picture.size
    ratio = size[0] / size[1]
    w, h = (width, width / ratio) if width / height < ratio else (height * ratio, height)
    w, h = w / zoom, h / zoom
    if round(w) < size[0]:
        raise ValueError(f"잘라 낸 자리의 너비 {round(w)}px가 만들 크기 {size[0]}px보다 작음: 자리를 넓히거나(zoom을 낮추기) 더 큰 사진을 고를 것")
    left = min(max(focus[0] * width - w / 2, 0), width - w)
    top = min(max(focus[1] * height - h / 2, 0), height - h)
    return picture.crop((round(left), round(top), round(left + w), round(top + h))).resize(size, Image.LANCZOS)


def made_of(picture, one, shape, source):
    """사진 한 장을 그 쓰임새의 꼴로(source: 자리를 적어 둔 쓰임새). MIDDLE에 든 것은 빌린 꼴로 자른 다음 그 가운데만 남긴다."""
    spot = one["cuts"][source]
    zoom = spot[2] if len(spot) > 2 else 1.0
    if shape not in MIDDLE:
        return cut(picture, SHAPES[shape], spot[:2], zoom)
    whole = cut(picture, SHAPES[source], spot[:2], zoom)
    width, height = SHAPES[shape]
    left = (whole.width - width) // 2
    return whole.crop((left, 0, left + width, height))


def wanted_width(one):
    """받아 올 너비. 가장 좁게 자르는 쓰임새에서도 흐려지지 않게 한다."""
    return round(WIDTH * max([1.0, *(spot[2] for spot in one["cuts"].values() if len(spot) > 2)]))


def fetch(url, width):
    # fit=max: 원본보다 크게 늘려 받지 않는다
    with urllib.request.urlopen(f"{url}?w={width}&fit=max&q=95&fm=jpg", timeout=90) as answer:
        return Image.open(io.BytesIO(answer.read())).convert("RGB")


def main(ids, only=None):
    book = json.loads(BOOK.read_text(encoding="utf-8"))["photos"]
    OUT.mkdir(parents=True, exist_ok=True)
    table = made.read()
    for one in book:
        shapes = [pair for pair in wanted(one) if not only or pair[0] == only]
        if (ids and one["id"] not in ids) or not shapes:
            continue
        picture = fetch(one["file"], wanted_width(one))
        for shape, source in shapes:
            target = OUT / f"{one['id']}-{shape}.webp"
            made_of(picture, one, shape, source).save(target, "WEBP", quality=QUALITY[shape], method=6)
            table[target.name] = {"from": made.recipe(one, shape), "sha256": made.digest(target)}
            print(target.name, target.stat().st_size // 1024, "KB")
    wanted_names = {f"{one['id']}-{shape}.webp" for one in book for shape, _ in wanted(one)}
    for path in OUT.glob("*.webp"):
        if path.name not in wanted_names:
            path.unlink()
            print(path.name, "지움")
    made.write({name: row for name, row in table.items() if name in wanted_names})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("ids", nargs="*")
    parser.add_argument("--shape", choices=sorted(SHAPES))
    told = parser.parse_args()
    main(set(told.ids), told.shape)
