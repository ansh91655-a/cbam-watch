"""작은 삽화: EU의 기관과 회원국. 입법 절차 화면의 기관 카드에 놓는다(집행위원회의 그림은 spots.py에 있다).

기관이 하는 일을 나타내는 모습만 그린다. 실제 건물, 깃발, 기관의 표장은 본뜨지 않는다.
"""
import math

from tools.art.iso import parts as p
from tools.art.iso.spots import put

CROWD = ("b", "y", "n", "b", "e", "b", "y", "n", "b", "e")


def _round(cx, cy, r, turn):
    angle = math.radians(turn)
    return cx + r * math.cos(angle), cy + r * math.sin(angle)


def _tier(c, cx, cy, inner, outer, low, high):
    """반원으로 두른 계단 한 층. 뒤(화면 위)에서 앞을 보고 앉는 자리라 안쪽 벽과 두 끝만 보인다."""
    turns = range(135, 316, 10)
    ends = (135, 315)
    for turn, tone in zip(ends, ("s2", "s3")):
        near, far = _round(cx, cy, inner, turn), _round(cx, cy, outer, turn)
        c.poly([(*near, 0), (*far, 0), (*far, high), (*near, high)], tone)
    curve = [_round(cx, cy, inner, turn) for turn in turns]
    half = len(curve) // 2 + 1
    # 안쪽 벽: 왼쪽 반은 오른쪽 앞을, 오른쪽 반은 왼쪽 앞을 본다
    for part, tone in ((curve[:half], "s3"), (curve[half - 1:], "s2")):
        c.poly([(*one, low) for one in part] + [(*one, high) for one in reversed(part)], tone)
    rim = [_round(cx, cy, outer, turn) for turn in turns]
    c.poly([(*one, high) for one in rim] + [(*one, high) for one in reversed(curve)], "s1")


@put(66, 66, .76, dy=6)
def parliament(c):
    """유럽의회: 반원으로 늘어선 의석과 연단."""
    cx = cy = 42
    for inner, outer, low, high, seats, shift in ((31, 43, 10, 15, 8, 0), (20, 31, 5, 10, 6, 2), (10, 20, 0, 5, 4, 1)):
        _tier(c, cx, cy, inner, outer, low, high)
        for at in range(seats):
            x, y = _round(cx, cy, (inner + outer) / 2, 146 + at * 158 / (seats - 1))
            p.person(c, x, y, CROWD[(at + shift) % len(CROWD)], .68, high)
    c.box(cx - 1, cy + 4, 0, 11, 7, 12, "n", top="y")


@put(60, 60, .82)
def council(c):
    """EU 이사회: 둥근 탁자에 둘러앉은 장관들."""
    cx = cy = 30
    seats = sorted((_round(cx, cy, 25, turn) + (at,) for at, turn in enumerate(range(22, 382, 45))), key=lambda seat: seat[0] + seat[1])
    behind = [seat for seat in seats if seat[0] + seat[1] < cx + cy]
    for x, y, at in behind:
        p.person(c, x, y, CROWD[at], .95)
    c.disc(cx + 3, cy + 3, 0, 18, "sh")
    c.cyl(cx, cy, 0, 6, 9, "g")
    c.cyl(cx, cy, 9, 18, 3, "w")
    c.disc(cx, cy, 12, 8, "b1")
    for x, y, at in seats[len(behind):]:
        p.person(c, x, y, CROWD[at], .95)


@put(62, 44, .8, dy=4)
def summit(c):
    """EU 정상회의: 단 위에 나란히 선 정상들."""
    p.shade(c, 0, 0, 62, 34)
    c.box(0, 0, 0, 62, 13, 14, "n")
    for at, x in enumerate((8, 23, 38, 53)):
        p.person(c, x, 6.5, CROWD[at + 4], .98, 14)
    c.box(0, 13, 0, 62, 13, 7, "b")
    for at, x in enumerate((15.5, 30.5, 45.5)):
        p.person(c, x, 19.5, ("y", "w", "e")[at], .98, 7)
    c.box(0, 26, 0, 62, 10, 1.6, "w")


@put(66, 58, .68, dy=2)
def court(c):
    """EU 사법재판소: 법원과 양팔저울."""
    p.columns(c, 0, 0, 54, 26, 24, 4)
    p.balance(c, 46, 50, 0, 46, 21, 0)


@put(50, 44, .84, dy=8)
def advisory(c):
    """자문기구: 의견을 내는 사람들."""
    for x, y, color in ((8, 14, "e"), (26, 12, "n"), (18, 30, "b"), (38, 28, "y")):
        p.person(c, x, y, color, 1.12)
    for x, z, w, h, color, lines in ((-4, 38, 26, 17, "w", 2), (26, 44, 24, 15, "b", 1)):
        c.box(x, 6, z, w, 2.4, h, color)
        c.poly([(x + w * .42, 8.4, z), (x + w * .64, 8.4, z), (x + w * .5, 8.4, z - 6)], f"{color}2")
        for at in range(lines + 1):
            c.left(x + 4, 8.4, z + h - 5.4 - at * 4.6, (w - 8) * (1 if at < lines else .6), 1.7, "b2" if color == "w" else "w1")


@put(54, 46, .84, dy=5)
def auditors(c):
    """유럽회계감사원: 장부와 동전을 살피는 돋보기."""
    p.shade(c, 0, 0, 40, 30)
    p.books(c, 0, 0, 0, ("n", "b"), 40, 30, 8)
    p.bars(c, 6, 9, (8, 14, 21), 6, 6, 4, ("b", "y", "e"))
    p.coin(c, 48, 14, 0, 9, 4, 3.6)
    p.magnifier(c, 26, 44, 24, 13)


@put(66, 66, .64)
def states(c):
    """회원국: 저마다 청사가 선 여러 나라."""
    for x, y, color, high in ((0, 0, "e", 3), (35, 0, "t", 5), (0, 35, "y", 5), (35, 35, "b", 3)):
        c.slab(x, y, 0, 31, 31, high, 6, color)
        c.disc(x + 18, y + 19, high, 10, "sh")
        c.box(x + 8, y + 9, high, 15, 12, 11, "w")
        c.left(x + 13.4, y + 21, high, 4.4, 7, "b2")
        c.gable(x + 6, y + 7, high + 11, 19, 16, 8, "n", "w", axis="y")


@put(60, 50, .8, dy=3)
def committee(c):
    """CBAM 위원회: 긴 탁자에서 초안을 검토하는 회원국 대표들."""
    for at, x in enumerate((10, 26, 42)):
        p.person(c, x, 6, CROWD[at], .95)
    p.person(c, -2, 25, "y", .95)
    p.shade(c, 5, 14, 46, 22)
    c.box(7, 16, 0, 4, 18, 9, "g")
    c.box(45, 16, 0, 4, 18, 9, "g")
    c.box(4, 13, 9, 48, 23, 3, "w")
    for x, y in ((9, 17), (25, 17), (40, 17), (12, 27), (29, 27)):
        c.flat(x, y, 12.1, 8, 6, "b1" if y == 17 else "g2")
    for at, x in enumerate((14, 30, 46)):
        p.person(c, x, 44, CROWD[at + 3], .95)


SCENES = {f"spot-{name}": scene for name, scene in {
    "parliament": parliament, "council": council, "summit": summit, "court": court, "advisory": advisory, "auditors": auditors, "states": states, "committee": committee,
}.items()}
