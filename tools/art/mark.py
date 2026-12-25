"""사이트 아이콘(표지)을 그린다. 저장소 맨 위에서 `python3 -m tools.art.mark`로 돌리면 site/assets/icon/의 SVG를 다시 만든다.

뜻: 오른쪽이 열린 육각형은 탄소(고리)이자 C이고, 안의 상자는 수입 제품, 금색 세로선은 제품이 지나는 국경이다.
금색 세로선은 머리의 이름표(CBAM | 규제동향)에 있는 선과 같다.
크기에 따라 두 가지로 그린다: 탭에 쓰는 작은 것은 상자를 빼고 선을 굵게, 48픽셀보다 큰 것은 상자까지 그린다.
PNG와 공유 미리보기 그림은 이 SVG로 tools/art/export.mjs가 찍는다.
"""
import math
import pathlib

OUT = pathlib.Path("site/assets/icon")
SIZE = 64
PAINT = """<defs>
<linearGradient id="deep" x1=".1" y1="0" x2=".9" y2="1"><stop offset="0" stop-color="#2a4a75"/><stop offset=".55" stop-color="#1b3354"/><stop offset="1" stop-color="#101d31"/></linearGradient>
<radialGradient id="light" cx=".16" cy=".04" r=".8"><stop offset="0" stop-color="#9fb6d2" stop-opacity=".22"/><stop offset="1" stop-color="#9fb6d2" stop-opacity="0"/></radialGradient>
<linearGradient id="ring" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#d3dde9"/></linearGradient>
<linearGradient id="border" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#dfba62"/><stop offset="1" stop-color="#cc9d34"/></linearGradient>
</defs>"""


def corners(cx, cy, radius):
    """꼭짓점이 위로 오는 육각형의 여섯 점: 위, 오른위, 오른아래, 아래, 왼아래, 왼위."""
    return [(cx + radius * math.cos(math.radians(angle)), cy + radius * math.sin(math.radians(angle))) for angle in (-90, -30, 30, 90, 150, 210)]


def points(rows):
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in rows)


def ring(cx, cy, radius, width):
    """오른쪽 변이 없는 육각형(C)."""
    top, right_up, right_down, bottom, left_down, left_up = corners(cx, cy, radius)
    return (f'<polyline points="{points([right_up, top, left_up, left_down, bottom, right_down])}" fill="none" stroke="url(#ring)" '
            f'stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>')


def box(cx, cy, radius):
    """등각 투영의 상자(수입 제품). 삽화와 같은 방향에서 빛을 받는다."""
    top, right_up, right_down, bottom, left_down, left_up = corners(cx, cy, radius)
    middle = (cx, cy)
    faces = (("#f2f5f9", [top, right_up, middle, left_up]), ("#b3c4d8", [left_up, middle, bottom, left_down]), ("#7391b5", [middle, right_up, right_down, bottom]))
    return "".join(f'<polygon points="{points(rows)}" fill="{color}"/>' for color, rows in faces)


def bar(x, y, width, height):
    """국경선."""
    return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{width / 2}" fill="url(#border)"/>'


def plate(corner):
    return "".join(f'<rect width="{SIZE}" height="{SIZE}" rx="{corner}" fill="url(#{name})"/>' for name in ("deep", "light"))


def small():
    return ring(26, 32, 17, 8.2) + bar(48.8, 9, 6.8, 46)


def full():
    return ring(27.4, 32, 19.4, 5.8) + box(27.4, 32, 10) + bar(50, 9.4, 5.4, 45.2)


def svg(inside, corner=15, scale=1.0):
    """판 위에 표지를 올린 SVG. scale은 판은 두고 표지만 줄이는 비율(기기가 둘레를 잘라 내는 아이콘에 쓴다)."""
    moved = inside if scale == 1 else f'<g transform="translate(32 32) scale({scale}) translate(-32 -32)">{inside}</g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}">{PAINT}{plate(corner)}{moved}</svg>\n'


DRAWINGS = {
    "favicon.svg": lambda: svg(small()),
    "mark.svg": lambda: svg(full()),
    "bleed.svg": lambda: svg(full(), corner=0, scale=0.92),      # 아이폰 홈 화면: 모서리는 기기가 둥글린다
    "maskable.svg": lambda: svg(full(), corner=0, scale=0.74),   # 안드로이드 홈 화면: 둘레를 원이나 물방울 꼴로 잘라 낸다
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, draw in DRAWINGS.items():
        (OUT / name).write_text(draw(), encoding="utf-8")
        print(name)


if __name__ == "__main__":
    main()
