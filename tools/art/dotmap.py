"""점 지도(사진이 없는 화면의 머리 띠와 공유 미리보기 그림)를 만든다. 유럽에서 동아시아까지를 점으로 찍고 EU 회원국과 한국을 따로 표시한다.

쓰는 법: python -m tools.art.dotmap <countries-50m.json의 경로> [출력 파일]
출력은 화면 모듈(site/js/ui/heromap.js)이다. 지도를 고칠 때만 손으로 돌리고, 평소의 자동 실행은 이 프로그램을 쓰지 않는다.

점은 줄마다 이어진 것끼리 한 선으로 적는다(선을 점선으로 그리면 점이 된다: 꾸밈의 stroke-dasharray). 점마다 적는 것보다 파일이 훨씬 작다.
"""
import json
import math
import pathlib
import sys

from tools.art import world

# 그리는 범위. 서쪽은 이베리아반도 바깥의 바다를 넉넉히 넣고, 동쪽은 일본까지, 남쪽은 싱가포르 아래까지, 북쪽은 스칸디나비아의 가운데까지.
# 가장자리는 화면에서 흐리게 지우므로(layout.css) EU와 한국이 가장자리에 걸리지 않게 여유를 둔다.
WEST, EAST, SOUTH, NORTH = -22.0, 146.5, -7.0, 64.0
WIDTH = 1120.0
SCALE = WIDTH / math.radians(EAST - WEST)   # 1라디안이 몇 px인가
STEP = 8.6      # 점 사이의 거리(px). 꾸밈(site/css/map.css의 --map-step)과 같아야 한다
ROW = STEP * 0.866
GLOW = (10.0, 49.5)   # EU 한가운데쯤. 뒤에 은은한 빛을 둔다.
HOME = (129.05, 35.1) # 부산. 뒤에 옅은 빛을 둔다.


def mercator(lat):
    return math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


TOP = mercator(NORTH)
HEIGHT = (TOP - mercator(SOUTH)) * SCALE


def project(lon, lat):
    return math.radians(lon - WEST) * SCALE, (TOP - mercator(lat)) * SCALE


def unproject(x, y):
    lat = math.degrees(2 * math.atan(math.exp(TOP - y / SCALE)) - math.pi / 2)
    return WEST + math.degrees(x / SCALE), lat


def classify(countries):
    """줄마다 점이 어느 나라 위인지 본다: [(y, [(x, 갈래)])]. 갈래는 "eu", "kr", "land"이고 바다의 점은 싣지 않는다."""
    found = world.shapes(countries)
    rows, row, y = [], 0, ROW / 2
    while y < HEIGHT:
        x = STEP / 2 + (STEP / 2 if row % 2 else 0)
        dots = []
        while x < WIDTH:
            code = world.country_at(found, *unproject(x, y))
            if code:
                dots.append((round(x, 2), "eu" if code in world.EU else "kr" if code == world.KOREA else "land"))
            x += STEP
        rows.append((round(y, 2), dots))
        y += ROW
        row += 1
    return rows


def runs(rows, kind):
    """한 갈래의 점들을 줄마다 이어진 것끼리 묶은 선들의 글. 선의 길이는 (점의 수 - 1) × STEP에 조금 더한 것이다(마지막 점이 빠지지 않게)."""
    out = []
    for y, dots in rows:
        start, count, last = None, 0, None
        for x, what in dots + [(None, None)]:
            joined = what == kind and last is not None and abs(x - last - STEP) < 0.01
            if joined:
                count += 1
            else:
                if start is not None:
                    out.append(f"M{start:g} {y:g}h{(count - 1) * STEP + 0.1:.1f}")
                start, count = (x, 1) if what == kind else (None, 0)
            last = x if what == kind else None
    return "".join(out)


def picture(rows):
    """점 지도와 그 뒤의 은은한 빛."""
    ex, ey = project(*GLOW)
    hx, hy = project(*HOME)
    return (
        f'<svg class="map" viewBox="0 0 {WIDTH:.0f} {HEIGHT:.0f}" role="img" '
        'aria-label="유럽에서 동아시아까지를 점으로 그린 지도. 밝은 점은 EU 회원국, 노란 점은 한국이다.">'
        '<defs>'
        f'<radialGradient id="map-glow" cx="{ex:.0f}" cy="{ey:.0f}" r="250" gradientUnits="userSpaceOnUse">'
        '<stop offset="0" class="map-glow-in"/><stop offset="1" class="map-glow-out"/></radialGradient>'
        f'<radialGradient id="map-glow-kr" cx="{hx:.0f}" cy="{hy:.0f}" r="120" gradientUnits="userSpaceOnUse">'
        '<stop offset="0" class="map-glow-kr-in"/><stop offset="1" class="map-glow-kr-out"/></radialGradient>'
        '</defs>'
        f'<rect class="map-glow" width="{WIDTH:.0f}" height="{HEIGHT:.0f}" fill="url(#map-glow)"/>'
        f'<rect class="map-glow" width="{WIDTH:.0f}" height="{HEIGHT:.0f}" fill="url(#map-glow-kr)"/>'
        f'<path class="map-dots map-land" d="{runs(rows, "land")}"/>'
        f'<path class="map-dots map-eu" d="{runs(rows, "eu")}"/>'
        f'<path class="map-dots map-kr" d="{runs(rows, "kr")}"/>'
        '</svg>'
    )


MODULE = """// 점 지도(사진이 없는 화면의 머리 띠와 공유 미리보기 그림). tools/art/dotmap.py가 만든 파일이므로 손으로 고치지 않는다.
// 나라 경계: Natural Earth(공개 자료), world-atlas(ISC)의 countries-50m.
const MAP = %s;

// 이 파일에 든 고정된 그림이고 데이터가 아니다. 지도 위에는 글을 얹지 않는다. 무엇을 그린 것인지는 그림의 설명글(aria-label)에만 적혀 있다.
export function heroMap() {
  const holder = document.createElement("div");
  holder.innerHTML = MAP;
  return holder;
}
"""


def main(argv):
    if not argv:
        print("쓰는 법: python -m tools.art.dotmap <countries-50m.json> [출력 파일]")
        return 1
    out = pathlib.Path(argv[1] if len(argv) > 1 else "site/js/ui/heromap.js")
    rows = classify(world.countries(argv[0]))
    module = MODULE % json.dumps(picture(rows), ensure_ascii=False)
    out.write_text(module, encoding="utf-8")
    counts = {kind: sum(1 for _, dots in rows for _, what in dots if what == kind) for kind in ("eu", "kr", "land")}
    print(json.dumps({"out": str(out), "bytes": len(module), **counts, "size": [round(WIDTH), round(HEIGHT)]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
