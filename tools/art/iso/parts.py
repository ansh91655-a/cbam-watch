"""여러 장면이 함께 쓰는 물건들. 첫 인자는 캔버스(engine.Canvas)이고, 자리는 밑면의 한 귀나 가운데다."""
import math


# ── 바닥 ──
def island(c, w, d, r=16, h=9, color="k"):
    """장면을 올려놓는 받침: 아래에 옅은 그늘, 그 위에 귀가 둥근 판."""
    c.slab(-5, -5, -h - 5, w + 10, d + 10, 5, r + 4, "j")
    c.slab(0, 0, -h, w, d, h, r, color)


def shade(c, x, y, w, d, z=0):
    """물건이 바닥에 드리우는 그늘(오른쪽 아래로)."""
    c.poly([(x, y + d, z), (x + w, y + d, z), (x + w, y, z), (x + w + 7, y + 5, z), (x + w + 7, y + d + 7, z), (x + 5, y + d + 7, z)], "sh")


def tree(c, x, y, size=1.0):
    c.disc(x + 2, y + 2, 0, 6 * size, "sh")
    c.cyl(x, y, 0, 1.4 * size, 6 * size, "o")
    c.cyl(x, y, 5 * size, 6.4 * size, 11 * size, "e", r2=3.6 * size)
    c.cyl(x, y, 13 * size, 4.8 * size, 11 * size, "e", r2=.6)


# ── 건물 ──
def windows(c, side, at, y0, z0, n, m, w, h, gx, gz, cls="s2", lit=()):
    """면 위의 창. side는 left(면의 y가 at)나 right(면의 x가 at)."""
    for row in range(m):
        for col in range(n):
            tone = "y1" if (col, row) in lit else cls
            if side == "left":
                c.left(y0 + col * (w + gx), at, z0 + row * (h + gz), w, h, tone)
            else:
                c.right(at, y0 + col * (w + gx), z0 + row * (h + gz), w, h, tone)


def chimney(c, x, y, z, h, r=6, color="w", bands=True):
    top = r * .72
    c.cyl(x, y, z, r, h, color, r2=top)
    if bands:
        for low, high in ((.72, .8), (.88, .96)):
            c.cyl(x, y, z + h * low, r - (r - top) * low, h * (high - low), "y", r2=r - (r - top) * high, lid=False)
    c.disc(x, y, z + h, top * .72, "n3")


def smoke(c, x, y, z, size=1.0, count=4, way=1):
    """굴뚝에서 나오는 연기: 위로 갈수록 크고 옅다."""
    cx, cy = c.at(x, y, z)
    for at in range(count):
        px, py, r = cx + way * (3 + at * 8.5) * size, cy - (5 + at * 9) * size, (4.2 + at * 2.3) * size
        c.raw(f'<circle class="sm" cx="{px:.1f}" cy="{py:.1f}" r="{r:.1f}" style="opacity:{.95 - at * .17:.2f}"/>', [(px - r, py - r), (px + r, py + r)])


def factory(c, x, y, w=62, d=44, h=26, n=3, color="w", roof="b"):
    shade(c, x, y, w, d)
    c.box(x, y, 0, w, d, h, color)
    c.left(x, y + d, 0, w, 4, "n2")
    c.right(x + w, y, 0, d, 4, "n3")
    windows(c, "left", y + d, x + 6, 11, 4, 1, (w - 27) / 4, 8, 5, 0)
    c.right(x + w, y + d * .3, 0, d * .38, 15, "s3")
    c.right(x + w, y + d * .3, 15, d * .38, 2.5, "y3")
    c.saw(x, y, h, w, d, 13, n, roof, color)


def office(c, x, y, w, d, floors, color="w", glass="s2", lit=((1, 1),), roof=None, floor=11):
    h = floors * floor + 6
    shade(c, x, y, w, d)
    c.box(x, y, 0, w, d, h, color, top=roof)
    cols, rows = max(1, int((w - 6) / 11)), max(1, int((d - 6) / 11))
    gap_w, gap_d = (w - cols * 7) / (cols + 1), (d - rows * 7) / (rows + 1)
    windows(c, "left", y + d, x + gap_w, 10, cols, floors - 1, 7, 6.5, gap_w, floor - 6.5, glass, lit)
    windows(c, "right", x + w, y + gap_d, 10, rows, floors - 1, 7, 6.5, gap_d, floor - 6.5, "s3")
    c.left(x + w * .36, y + d, 0, w * .28, 7.5, "n2")
    c.box(x + 5, y + 5, h, w - 10, d - 10, 2.4, color)


def columns(c, x, y, w=70, d=46, h=30, n=5, color="w", roof="b"):
    """기관의 건물: 계단, 기둥, 세모 지붕. 어느 나라의 건물도 본뜨지 않는다."""
    shade(c, x - 6, y - 4, w + 12, d + 14)
    for step in range(3):
        c.box(x - 6 + step * 2, y - 4 + step * 2, step * 2.6, w + 12 - step * 4, d + 14 - step * 5, 2.6, "g" if step % 2 else color)
    base = 7.8
    c.box(x + 4, y + 2, base, w - 8, d - 12, h, "s")
    gap = (w - 6) / (n - 1)
    for at in range(n):
        c.cyl(x + 3 + at * gap, y + d - 3, base, 2.7, h, color)
    for at in range(1, 3):
        c.cyl(x + w - 3, y + d - 3 - at * (d - 8) / 2, base, 2.7, h, color)
    c.box(x - 1, y - 1, base + h, w + 2, d + 3, 5, color)
    c.gable(x - 3, y - 3, base + h + 5, w + 6, d + 7, 15, roof, color, axis="y")
    # 박공의 동그라미
    mid = x + w / 2
    c.poly([(mid + 4.4 * math.cos(t / 12 * math.pi), y + d + 4, base + h + 10.5 + 4.4 * math.sin(t / 12 * math.pi)) for t in range(24)], "y2")


# ── 나르는 것 ──
def container(c, x, y, z, color, length=22, axis="x"):
    w, d = (length, 9) if axis == "x" else (9, length)
    c.box(x, y, z, w, d, 9, color)
    for at in range(1, int(length / 3.6)):
        if axis == "x":
            c.line([(x + at * 3.6, y + d, z + 1.4), (x + at * 3.6, y + d, z + 7.6)], "rib")
        else:
            c.line([(x + w, y + at * 3.6, z + 1.4), (x + w, y + at * 3.6, z + 7.6)], "rib")


def ship(c, x, y, length=104, color="n", load=("b", "y", "w", "t", "b", "w", "y", "b")):
    """x축으로 나아가는 컨테이너선. (x, y)는 선미의 뒤쪽 귀."""
    d, h, nose = 26, 13, 20
    # 물살
    c.poly([(x - 8, y + d + 5, -1), (x + length - nose, y + d + 5, -1), (x + length + 12, y + d / 2, -1), (x + length - nose, y - 5, -1), (x - 8, y - 5, -1)], "wake")
    deck = [(x, y, h), (x + length - nose, y, h), (x + length, y + d / 2, h + 3), (x + length - nose, y + d, h), (x, y + d, h)]
    c.poly([(x + 3, y + d, 0), (x + length - nose - 4, y + d, 0), (x + length - nose, y + d, h), (x, y + d, h)], f"{color}2")
    c.poly([(x + length - nose - 4, y + d, 0), (x + length - 7, y + d / 2, 0), (x + length, y + d / 2, h + 3), (x + length - nose, y + d, h)], f"{color}3")
    c.poly([(x + 3, y + d, 0), (x + length - nose - 4, y + d, 0), (x + length - nose - 3, y + d, 3), (x + 2.4, y + d, 3)], "y2")
    c.poly([(x + length - nose - 4, y + d, 0), (x + length - 7, y + d / 2, 0), (x + length - 6, y + d / 2, 3.6), (x + length - nose - 3, y + d, 3)], "y3")
    c.poly(deck, "g1")
    # 함교
    c.box(x + 5, y + 4, h, 13, d - 8, 24, "w")
    c.left(x + 7, y + d - 4, h + 17, 9, 4, "s2")
    c.right(x + 18, y + 6, h + 17, d - 12, 4, "s3")
    c.box(x + 4, y + 2, h + 24, 15, d - 4, 2.4, "b")
    c.cyl(x + 9, y + d / 2, h + 26, 2.6, 8, "y")
    # 컨테이너
    at = 0
    for row in range(2):
        for col in range(3):
            for level in range(2 if (row + col) % 2 else 1 + (col == 1)):
                container(c, x + 21 + col * 19.5, y + 3.5 + row * 10, h + level * 9, load[at % len(load)], length=18.5)
                at += 1


def truck(c, x, y, load="b", cab="y"):
    """y축으로 나아가는 트럭."""
    shade(c, x, y, 13, 44)
    for at in (6, 26, 33):
        c.poly([(x + 13, y + at + 3.4 * math.cos(t / 10 * math.pi), 3.4 + 3.4 * math.sin(t / 10 * math.pi)) for t in range(20)], "n3")
    c.box(x, y, 3.5, 13, 32, 2.4, "g")
    c.box(x + .6, y + .6, 5.9, 11.8, 28, 13, load)
    c.box(x + .6, y + 32.5, 3.5, 11.8, 10.5, 12, cab)
    c.left(x + 2, y + 43, 9.5, 9, 4.6, "s2")
    c.right(x + 12.4, y + 34.6, 9.5, 5.5, 4.6, "s3")
    c.poly([(x + 13, y + 38 + 3.4 * math.cos(t / 10 * math.pi), 3.4 + 3.4 * math.sin(t / 10 * math.pi)) for t in range(20)], "n3")


def crane(c, x, y, h=62, reach=46):
    """항구의 크레인: 두 다리와 물 쪽(x축)으로 뻗은 팔."""
    for dy in (0, 26):
        for dx in (0, 16):
            c.box(x + dx, y + dy, 0, 3.4, 3.4, h, "y")
    c.box(x, y, h * .46, 19.4, 3.4, 3, "y")
    c.box(x, y + 26, h * .46, 19.4, 3.4, 3, "y")
    c.box(x - 12, y + 11, h, reach + 30, 7, 5, "y")
    c.box(x + 3, y + 6, h + 5, 13, 16, 8, "n")
    c.line([(x + 10, y + 14.5, h + 24), (x + reach + 14, y + 14.5, h + 5)], "cable")
    c.line([(x + 10, y + 14.5, h + 24), (x - 11, y + 14.5, h + 5)], "cable")
    c.box(x + 8, y + 12, h + 5, 4, 5, 20, "y")


# ── 서류와 표 ──
def paper(c, x, y, z, w, h, side="left", lines=5, head="b2", seal=None, color="w"):
    """세워 둔 서류 한 장(얇은 상자). side가 left면 왼쪽 앞을, right면 오른쪽 앞을 본다."""
    if side == "left":
        c.box(x, y, z, w, 2.2, h, color)
        put = lambda a, b, cw, ch, cls: c.left(x + a, y + 2.2, z + b, cw, ch, cls)
    else:
        c.box(x, y, z, 2.2, w, h, color)
        put = lambda a, b, cw, ch, cls: c.right(x + 2.2, y + w - a - cw, z + b, cw, ch, cls)
    put(w * .14, h - h * .2, w * .46, h * .07, head)
    step = h * .58 / max(lines, 1)
    for at in range(lines):
        put(w * .14, h * .7 - (at + 1) * step + step * .3, w * (.72 if at % 3 != 2 else .5), max(1.4, h * .035), "g2")
    if seal:
        plane(c, side, x, y, z, 2.2, w * .74, h * .2, lambda u, v: None)
        ring(c, side, (x, y, z), 2.2, w * .74, h * .2, min(w, h) * .13, seal)


def plane(c, side, x, y, z, thick, u, v, _):
    return (x + u, y + thick, z + v) if side == "left" else (x + thick, y - u, z + v)


def ring(c, side, origin, thick, u, v, r, cls, w=None):
    """세워 둔 면 위의 원."""
    x, y, z = origin
    points = []
    for step in range(0, 360, 15):
        du, dv = r * math.cos(math.radians(step)), r * math.sin(math.radians(step))
        points.append((x + u + du, y + thick, z + v + dv) if side == "left" else (x + thick, y + u + du, z + v + dv))
    c.poly(points, cls)


def stack(c, x, y, z, w, d, n, step=2.6, color="w", edge="g", mark=None):
    """눕혀 쌓은 종이(인증서 묶음). 맨 위 장에 줄과 도장을 그린다."""
    for at in range(n):
        off = (at % 3 - 1) * .8
        c.box(x + off, y - off, z + at * step, w, d, step - .7, color)
    top = z + n * step - .7
    off = ((n - 1) % 3 - 1) * .8
    x, y = x + off, y - off
    c.flat(x + w * .14, y + d * .16, top, w * .5, d * .1, "b2")
    for at in range(3):
        c.flat(x + w * .14, y + d * (.4 + at * .17), top, w * (.62 if at < 2 else .36), d * .05, "g2")
    if mark:
        c.disc(x + w * .78, y + d * .74, top, min(w, d) * .13, mark)


def coin(c, x, y, z, r=11, n=3, step=4, color="y", sign="euro"):
    """쌓은 동전. 맨 위 동전에 화폐 기호를 새긴다."""
    for at in range(n):
        off = ((at * 7) % 3 - 1) * .7
        c.cyl(x + off, y - off, z + at * step, r, step - .5, color)
    off = (((n - 1) * 7) % 3 - 1) * .7
    x, y, top = x + off, y - off, z + n * step - .5
    c.disc(x, y, top, r * .8, f"{color}2")
    c.disc(x, y, top, r * .74, f"{color}1")
    glyph(c, sign, lambda u, v: (x + (u - v) * r * .36, y - (u + v) * r * .36, top))   # 화면에서 바로 서 보이게 놓는다


def glyph(c, name, put):
    """면 위에 새기는 기호. put(u, v)는 -1..1의 자리를 공간의 점으로 바꾼다."""
    arc = lambda cx, cy, r, one, two: [(cx + r * math.cos(math.radians(t)), cy + r * math.sin(math.radians(t))) for t in range(one, two + (1 if two > one else -1), 15 if two > one else -15)]
    marks = {
        "euro": [arc(.1, 0, .78, 45, 315), [(-1, .2), (.3, .2)], [(-1, -.2), (.2, -.2)]],
        "pound": [arc(.12, .42, .44, 20, 200) + [(-.3, -.1), (-.5, -.78)], [(-.7, -.8), (.62, -.8)], [(-.66, -.05), (.3, -.05)]],
        "won": [[(-.85, .7), (-.42, -.7), (0, .55), (.42, -.7), (.85, .7)], [(-1, .1), (1, .1)]],
        "check": [[(-.7, 0), (-.2, -.55), (.75, .6)]],
        "tickw": [[(-.8, 0), (-.2, -.6), (.85, .7)]],
        "cross": [[(-.6, -.6), (.6, .6)], [(-.6, .6), (.6, -.6)]],
        "co2": [arc(-.62, .05, .36, 50, 310), arc(.2, .05, .36, 0, 360)],
    }
    for points in marks[name]:
        c.line([put(u, v) for u, v in points], "gl white" if name == "tickw" else "gl")


def board(c, x, y, z, w, h, side="left", color="n"):
    """세워 둔 판(화면). 안쪽에 그릴 자리를 돌려주는 함수를 준다."""
    if side == "left":
        c.box(x, y, z, w, 3, h, "g")
        c.left(x + 2, y + 3, z + 2, w - 4, h - 4, f"{color}2")
        return lambda u, v: (x + 2 + u * (w - 4), y + 3, z + 2 + v * (h - 4))
    c.box(x, y, z, 3, w, h, "g")
    c.right(x + 3, y + 2, z + 2, w - 4, h - 4, f"{color}2")
    return lambda u, v: (x + 3, y + w - 2 - u * (w - 4), z + 2 + v * (h - 4))


def bars(c, x, y, heights, w=9, d=9, gap=4, colors=None, axis="x"):
    for at, high in enumerate(heights):
        color = (colors or ["b"])[at % len(colors or ["b"])]
        px, py = (x + at * (w + gap), y) if axis == "x" else (x, y + at * (d + gap))
        shade(c, px, py, w, d)
        c.box(px, py, 0, w, d, high, color)


def calendar(c, x, y, z=0, w=54, h=44, mark=(3, 1), color="b", side="left"):
    """세워 둔 달력. mark는 표시할 칸(열, 아래에서 센 줄)."""
    if side != "left":
        raise ValueError("달력은 왼쪽 앞을 본다")
    shade(c, x, y, w, 9)
    c.box(x, y, z, w, 9, h, "w")
    c.left(x, y + 9, z + h - 11, w, 11, f"{color}2")
    c.right(x + w, y, z + h - 11, 9, 11, f"{color}3")
    c.flat(x, y, z + h, w, 9, f"{color}1")
    for at in (.2, .4, .6, .8):
        c.cyl(x + w * at, y + 9, z + h - 3, 1.3, 7, "g")
    cols, rows = 5, 3
    cw, ch = (w - 10) / cols, (h - 17) / rows
    for row in range(rows):
        for col in range(cols):
            cls = "y2" if (col, row) == mark else "k2"
            c.left(x + 5 + col * cw + 1, y + 9, z + 3 + row * ch + 1, cw - 2, ch - 2, cls)


def shield(c, x, y, z, size=30, color="b", sign="check"):
    """세워 둔 방패(왼쪽 앞을 본다)."""
    shape = [(-1, .9), (-.5, .86), (0, 1.12), (.5, .86), (1, .9), (1, .1), (.82, -.42), (.46, -.82), (0, -1.12), (-.46, -.82), (-.82, -.42), (-1, .1)]
    half = size / 2
    put = lambda u, v, dy: (x + half + u * half, y + dy, z + half * 1.12 + v * half)
    thick = 6
    # 두께: 오른쪽 가장자리만 보인다
    edge = [(0, 1.12), (.5, .86), (1, .9), (1, .1), (.82, -.42), (.46, -.82), (0, -1.12)]
    for one, two in zip(edge, edge[1:]):
        c.poly([put(*one, 0), put(*two, 0), put(*two, thick), put(*one, thick)], f"{color}3" if one[0] >= .4 or two[0] >= .4 else f"{color}1")
    c.poly([put(u, v, thick) for u, v in shape], f"{color}2")
    c.poly([put(u * .8, v * .8, thick) for u, v in shape], f"{color}1")
    glyph(c, sign, lambda u, v: put(u * .42, v * .42, thick))


def magnifier(c, x, y, z, r=15, side="left"):
    """세워 둔 돋보기(왼쪽 앞을 본다). (x, y, z)는 알의 가운데."""
    turns = range(0, 360, 12)
    c.line([(x + r * .74, y, z - r * .74), (x + r * 1.62, y, z - r * 1.62)], "n hand")
    c.poly([(x + r * math.cos(math.radians(t)), y, z + r * math.sin(math.radians(t))) for t in turns], "lens")
    c.line([(x + r * math.cos(math.radians(t)), y, z + r * math.sin(math.radians(t))) for t in turns], "n rim", close=True)
    c.line([(x + r * .62 * math.cos(math.radians(t)), y, z + r * .62 * math.sin(math.radians(t))) for t in range(105, 175, 10)], "hi pq")


def books(c, x, y, z, colors=("b", "y", "n"), w=46, d=32, h=8):
    for at, color in enumerate(colors):
        off = (at % 2) * 3
        c.box(x + off, y - off * .5, z + at * h, w, d, h, color)
        c.poly([(x + off + w, y - off * .5 + 1.4, z + at * h + 1.6), (x + off + w, y - off * .5 + d, z + at * h + 1.6), (x + off + w, y - off * .5 + d, z + at * h + h - 1.6), (x + off + w, y - off * .5 + 1.4, z + at * h + h - 1.6)], "w2")
        c.left(x + off + 6, y - off * .5 + d, z + at * h + 2.4, 10, h - 4.8, "w1" if color != "w" else "b2")


def disks(c, x, y, z=0, r=18, n=3, h=11):
    """등록부: 원판을 쌓은 저장소."""
    c.disc(x + 4, y + 4, z, r + 2, "sh")
    for at in range(n):
        c.cyl(x, y, z + at * (h + 2), r, h, "n" if at % 2 == 0 else "b")
        c.cyl(x, y, z + at * (h + 2) + h, r - 1.4, 2, "w")
    top = z + n * (h + 2)
    c.cyl(x, y, top - 2, r, 2, "b")


def person(c, x, y, color="b", size=1.0, z=0):
    """사람을 나타내는 말."""
    c.disc(x + 2, y + 2, z, 6 * size, "sh")
    c.cyl(x, y, z, 6 * size, 15 * size, color, r2=3.4 * size)
    c.ball(x, y, z + 20 * size, 5 * size, "p")


def pin(c, x, y, z=0, color="y", size=1.0):
    """자리를 가리키는 핀(화면을 본다)."""
    cx, cy = c.at(x, y, z)
    s = size
    c.disc(x, y, z, 4 * s, "sh")
    c.raw(f'<path class="{color}2" d="M{cx:.1f} {cy:.1f}C{cx - 4 * s:.1f} {cy - 10 * s:.1f} {cx - 11 * s:.1f} {cy - 13 * s:.1f} {cx - 11 * s:.1f} {cy - 22 * s:.1f}A{11 * s:.1f} {11 * s:.1f} 0 0 1 {cx + 11 * s:.1f} {cy - 22 * s:.1f}C{cx + 11 * s:.1f} {cy - 13 * s:.1f} {cx + 4 * s:.1f} {cy - 10 * s:.1f} {cx:.1f} {cy:.1f}Z"/>'
          f'<circle class="w1" cx="{cx:.1f}" cy="{cy - 22 * s:.1f}" r="{4.6 * s:.1f}"/>', [(cx - 11 * s, cy - 33 * s), (cx + 11 * s, cy)])


def arrow(c, points, z=.4, cls="path", head=6, color="y2"):
    """바닥 위의 길과 화살촉."""
    c.line([(x, y, z) for x, y in points], cls)
    (x0, y0), (x1, y1) = points[-2], points[-1]
    size = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / size, (y1 - y0) / size
    c.poly([(x1 + ux * head, y1 + uy * head, z), (x1 - uy * head * .75, y1 + ux * head * .75, z), (x1 + uy * head * .75, y1 - ux * head * .75, z)], color)


# ── 제품과 설비 ──
def coil(c, x, y, z, r=12, length=20, color="g", axis="x"):
    c.roll(x, y, z + r, r, length, color, axis=axis, hole=.42)
    for scale in (.8, .62):
        turns = range(0, 360, 12)
        c.line([((x + length, y + r * scale * math.cos(math.radians(t)), z + r + r * scale * math.sin(math.radians(t))) if axis == "x"
                 else (x + r * scale * math.cos(math.radians(t)), y + length, z + r + r * scale * math.sin(math.radians(t)))) for t in turns], "rib", close=True)


def ingot(c, x, y, z, color="g", w=26, d=9, h=6, inset=2):
    """사다리꼴 주괴."""
    a, b = [(x, y), (x + w, y), (x + w, y + d), (x, y + d)], [(x + inset, y + inset), (x + w - inset, y + inset), (x + w - inset, y + d - inset), (x + inset, y + d - inset)]
    c.poly([(*a[3], z), (*a[2], z), (*b[2], z + h), (*b[3], z + h)], f"{color}2")
    c.poly([(*a[1], z), (*a[2], z), (*b[2], z + h), (*b[1], z + h)], f"{color}3")
    c.poly([(*one, z + h) for one in b], f"{color}1")


def ingots(c, x, y, z, rows=(3, 2, 1), color="g"):
    for level, count in enumerate(rows):
        for at in range(count):
            ingot(c, x, y + level * 5.4 + at * 10.6, z + level * 6.4, color)


def bag(c, x, y, z, color="w", w=22, d=13, h=6, mark="b2"):
    """눕힌 포대."""
    c.slab(x, y, z, w, d, h, 4, color)
    c.flat(x + w * .28, y + d * .3, z + h, w * .44, d * .4, mark)


def silo(c, x, y, z=0, r=10, h=40, color="w", cap=9, band="b"):
    c.disc(x + 3, y + 3, z, r + 1, "sh")
    c.cyl(x, y, z, r, h, color)
    c.cyl(x, y, z + h * .7, r + .2, h * .1, band, lid=False)
    c.cyl(x, y, z + h, r, cap, "g", r2=r * .22)


def tank(c, x, y, z, r=9, length=44, color="w", axis="x", band="b"):
    """누운 저장탱크와 받침."""
    if axis == "x":
        for at in (.18, .72):
            c.box(x + length * at, y - r * .7, z, 4, r * 1.4, r * .9, "g")
    else:
        for at in (.18, .72):
            c.box(x - r * .7, y + length * at, z, r * 1.4, 4, r * .9, "g")
    c.roll(x, y, z + r * 1.7, r, length, color, axis=axis)
    if axis == "x":
        c.roll(x + length * .42, y, z + r * 1.7, r + .3, length * .1, band, axis=axis, face="none")


def sphere(c, x, y, z=0, r=15, color="w", band="b"):
    """공 모양 저장탱크."""
    c.disc(x + 3, y + 3, z, r * .8, "sh")
    for turn in range(20, 200, 40):
        px, py = x + r * .62 * math.cos(math.radians(turn)), y + r * .62 * math.sin(math.radians(turn))
        c.line([(px, py, z), (px, py, z + r * .9)], "leg")
    c.ball(x, y, z + r * 1.35, r, color)


def pylon(c, x, y, h=78, color="n"):
    """송전탑. 전선은 wires로 잇는다."""
    foot, waist = 10, 3
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        c.line([(x + dx * foot, y + dy * foot, 0), (x + dx * waist, y + dy * waist, h * .62), (x, y, h)], f"{color} steel")
    for low, high in ((0, .22), (.22, .42), (.42, .62)):
        a, b = foot - (foot - waist) * low / .62, foot - (foot - waist) * high / .62
        c.line([(x - a, y + a, h * low), (x + b, y + b, h * high)], f"{color} brace")
        c.line([(x + a, y + a, h * low), (x - b, y + b, h * high)], f"{color} brace")
        c.line([(x + a, y - a, h * low), (x + b, y + b, h * high)], f"{color} brace")
        c.line([(x + a, y + a, h * low), (x + b, y - b, h * high)], f"{color} brace")
    for level, arm in ((.66, 17), (.8, 13)):
        c.line([(x - arm, y, h * level), (x + arm, y, h * level)], f"{color} steel")
        c.line([(x - arm, y, h * level), (x, y, h * (level + .08)), (x + arm, y, h * level)], f"{color} brace")
    return [(x + side * arm, y, h * level - 3) for level, arm in ((.66, 17), (.8, 13)) for side in (-1, 1)]


def wires(c, one, two, sag=9):
    """두 자리를 잇는 늘어진 전선."""
    for a, b in zip(one, two):
        points = []
        for step in range(0, 11):
            t = step / 10
            points.append(tuple(a[k] + (b[k] - a[k]) * t for k in range(2)) + (a[2] + (b[2] - a[2]) * t - sag * 4 * t * (1 - t),))
        c.line(points, "wire")


def turbine(c, x, y, h=64, size=22, turn=20):
    """풍력발전기."""
    c.disc(x + 2, y + 2, 0, 5, "sh")
    c.cyl(x, y, 0, 3, h, "w", r2=1.6)
    c.box(x - 2.4, y - 5, h - 1, 4.8, 9, 4.8, "w")
    hub = (x, y + 4.4, h + 1.6)
    for blade in range(3):
        t = math.radians(turn + blade * 120)
        dx, dz = math.sin(t), math.cos(t)
        c.poly([(hub[0] + dz * 1.7, hub[1], hub[2] - dx * 1.4), (hub[0] + dx * size, hub[1], hub[2] + dz * size), (hub[0] - dz * 1.4, hub[1], hub[2] + dx * 1.4)], "blade")
    ring(c, "left", (hub[0], hub[1], hub[2]), 0, 0, 0, 2.2, "y2")


def solar(c, x, y, w=30, d=18, h=13):
    """기울인 태양광 판."""
    c.line([(x + 4, y, 0), (x + 4, y, h)], "leg")
    c.line([(x + w - 4, y, 0), (x + w - 4, y, h)], "leg")
    c.poly([(x, y, h), (x + w, y, h), (x + w, y + d, 2), (x, y + d, 2)], "b2")
    for at in (1, 2, 3):
        c.line([(x + w * at / 4, y, h), (x + w * at / 4, y + d, 2)], "grid")
    c.line([(x, y + d / 2, h / 2 + 1), (x + w, y + d / 2, h / 2 + 1)], "grid")


def gavel(c, x, y, z=0):
    """받침 위의 망치."""
    c.cyl(x, y, z, 17, 5, "n")
    c.cyl(x, y, z + 5, 13, 3, "y")
    c.roll(x - 14, y, z + 17, 8, 28, "b", axis="x")
    c.roll(x - 10, y, z + 17, 8.6, 4, "y", axis="x", face="none")
    c.roll(x + 7, y, z + 17, 8.6, 4, "y", axis="x", face="none")
    c.line([(x, y + 4, z + 19), (x, y + 44, z + 27)], "n hand")
    c.line([(x, y + 4, z + 20.4), (x, y + 43, z + 28.4)], "hi pq")


def weigh(c, x, y, w=60, d=46):
    """무게를 다는 판과 눈금 기둥."""
    shade(c, x, y, w, d)
    c.box(x, y, 0, w, d, 5, "n")
    c.box(x + 3, y + 3, 5, w - 6, d - 6, 2.4, "g")


def dial(c, x, y, z, r=11, share=.7):
    """세워 둔 동그란 눈금판(왼쪽 앞을 본다)."""
    turns = range(0, 360, 12)
    put = lambda rr, t: (x + rr * math.cos(math.radians(t)), y, z + rr * math.sin(math.radians(t)))
    c.poly([put(r, t) for t in turns], "n2")
    c.poly([put(r * .84, t) for t in turns], "w1")
    for t in range(0, 181, 30):
        c.line([put(r * .62, t), put(r * .76, t)], "tick")
    c.line([put(0, 0), put(r * .62, 180 - 180 * share)], "needle")
    c.poly([put(r * .12, t) for t in turns], "n2")


def flag(c, x, y, z=0, h=30, color="y", size=1.0):
    c.line([(x, y, z), (x, y, z + h)], "leg")
    c.poly([(x, y, z + h), (x + 16 * size, y, z + h - 4 * size), (x, y, z + h - 9 * size)], f"{color}2")


def sign(c, x, y, z=0, size=34, color="y"):
    """세워 둔 세모 표지와 느낌표."""
    c.box(x + size / 2 - 1.6, y, z, 3.2, 3.2, 14, "g")
    base = z + 12
    outer = [(x, y + 4, base), (x + size, y + 4, base), (x + size / 2, y + 4, base + size * .92)]
    c.poly([(x + size, y, base), (x + size, y + 4, base), (x + size / 2, y + 4, base + size * .92), (x + size / 2, y, base + size * .92)], f"{color}3")
    c.poly(outer, f"{color}2")
    mid = (x + size / 2, base + size * .31)
    c.poly([(mid[0] + (px - mid[0]) * .72, py, mid[1] + (pz - mid[1]) * .72) for px, py, pz in outer], f"{color}1")
    c.poly([(mid[0] - 2.2, y + 4, base + size * .56), (mid[0] + 2.2, y + 4, base + size * .56), (mid[0] + 1.3, y + 4, base + size * .27), (mid[0] - 1.3, y + 4, base + size * .27)], "n2")
    ring(c, "left", (mid[0], y + 4, base + size * .185), 0, 0, 0, 1.9, "n2")


def balance(c, x, y, z=0, h=58, arm=27, tilt=4):
    """양팔저울."""
    c.disc(x + 3, y + 3, z, 15, "sh")
    c.cyl(x, y, z, 14, 4, "n")
    c.cyl(x, y, z + 4, 10, 3, "y")
    c.cyl(x, y, z + 7, 2.4, h - 7, "n")
    for side, dz in ((-1, tilt), (1, -tilt)):
        end = (x + side * arm, y, z + h - 2 + dz)
        for dx, dy in ((-9, 0), (9, 0), (0, 9)):
            c.line([end, (end[0] + dx, end[1] + dy, end[2] - 25)], "cable")
        c.cyl(end[0], end[1], end[2] - 28, 11, 3, "b")
    c.line([(x - arm, y, z + h - 2 + tilt), (x + arm, y, z + h - 2 - tilt)], "n hand")
    c.ball(x, y, z + h + 1, 4, "y")


def openbook(c, x, y, z=0, w=128, d=88, text=True):
    """펼친 책. 두 쪽이 y축과 나란한 가운데 금에서 만난다."""
    shade(c, x, y, w, d, z)
    c.box(x - 3, y - 3, z, w + 6, d + 6, 3, "b")
    mid = x + w / 2
    for at in range(4):
        c.box(x + at * .6, y + at * .3, z + 3 + at * 1.6, w - at * 1.2, d - at * .6, 1.5, "w")
    top = z + 9.4
    c.flat(mid - 1.4, y, top, 2.8, d, "w3")
    if text:
        for page in (x + 8, mid + 8):
            for row in range(6):
                c.flat(page, y + 10 + row * 11, top, (w / 2 - 18) * (1 if row % 3 != 2 else .62), 2.4, "g1")
    c.poly([(x + w - 20, y + d, top), (x + w - 12, y + d, top), (x + w - 12, y + d, top - 9), (x + w - 16, y + d, top - 6), (x + w - 20, y + d, top - 9)], "y2")
    return top


def vault(c, x, y, z, w, d, color="b"):
    """반원 지붕(용마루가 x축과 나란하다). 우체통, 터널처럼 상자 위에 얹는다."""
    r, mid = d / 2, y + d / 2
    ring = lambda turn: (mid + r * math.cos(math.radians(turn)), z + r * math.sin(math.radians(turn)))
    for one, two, tone in ((0, 40, 2), (40, 85, 1), (85, 130, 1)):
        edge = [ring(one + (two - one) * at / 6) for at in range(7)]
        c.poly([(x, a, b) for a, b in edge] + [(x + w, a, b) for a, b in reversed(edge)], f"{color}{tone}")
    c.poly([(x + w, *ring(turn)) for turn in range(0, 181, 10)], f"{color}3")


def calculator(c, x, y, z=0, w=50, d=74):
    shade(c, x, y, w, d, z)
    c.slab(x, y, z, w, d, 9, 6, "n")
    c.flat(x + 6, y + 7, z + 9, w - 12, 15, "s1")
    c.flat(x + w - 24, y + 11, z + 9, 14, 7, "n2")
    size = (w - 12 - 9) / 4
    for row in range(4):
        for col in range(4):
            c.box(x + 6 + col * (size + 3), y + 28 + row * (size + 3), z + 9, size, size, 2.6, "y" if col == 3 else "w")


def cabinet(c, x, y, z=0, w=44, d=34, h=66, rows=3, opened=1):
    shade(c, x, y, w, d, z)
    c.box(x, y, z, w, d, h, "b")
    tall = (h - 8) / rows
    for row in range(rows):
        low = z + 4 + row * tall
        if row == opened:
            continue
        c.left(x + 4, y + d, low + 1.5, w - 8, tall - 3, "b1")
        c.left(x + w / 2 - 6, y + d, low + tall * .55, 12, 2.6, "w1")
    low = z + 4 + opened * tall
    c.left(x + 4, y + d, low + 1.5, w - 8, tall - 3, "n3")
    c.box(x + 4, y + d, low + 1.5, w - 8, 22, tall - 3, "b")
    for at in range(4):
        c.box(x + 7, y + d + 3 + at * 4.6, low + 4, w - 14, 1.6, tall + 3 - at * .6, "wyws"[at])
    c.left(x + 4, y + d + 22, low + 1.5, w - 8, tall - 3, "b1")
    c.left(x + w / 2 - 6, y + d + 22, low + tall * .55, 12, 2.6, "w1")


def carton(c, x, y, z=0, w=60, d=52, h=44):
    """상표와 막대 부호가 붙은 상자."""
    shade(c, x, y, w, d, z)
    c.box(x, y, z, w, d, h, "o")
    c.flat(x + w * .42, y, z + h, w * .16, d, "y1")
    c.left(x + w * .42, y + d, z + h - 9, w * .16, 9, "y2")
    c.left(x + 5, y + d, z + 6, w * .56, h * .5, "w1")
    at = x + 8
    for wide in (1.6, .8, 2.4, .8, 1.2, 2, .8, 1.6, 2.4, .8, 1.2, .8, 2):
        c.left(at, y + d, z + 13, wide, h * .5 - 10, "n2")
        at += wide + .9
        if at > x + 5 + w * .56 - 4:
            break
    for one in range(6):
        c.left(x + 8 + one * 5, y + d, z + 8.6, 3.2, 2.2, "g3")


def signpost(c, x, y, z=0, h=74):
    c.disc(x + 3, y + 3, z, 7, "sh")
    c.cyl(x, y, z, 6, 3, "n")
    c.cyl(x, y, z + 3, 2.2, h, "g")
    for level, side, color in ((.9, 1, "y"), (.68, -1, "b"), (.46, 1, "w")):
        low, wide = z + h * level - 6, 32
        x0 = x - 6 if side > 0 else x + 6
        points = [(x0, y + 3, low), (x0 + side * wide, y + 3, low), (x0 + side * (wide + 7), y + 3, low + 6), (x0 + side * wide, y + 3, low + 12), (x0, y + 3, low + 12)]
        c.poly([(px, y - .5, pz) for px, _, pz in points], f"{color}3")
        c.poly(points, f"{color}2")
        for row in range(2):
            a, b = x0 + side * 6, x0 + side * (wide - 4 - row * 9)
            c.left(min(a, b), y + 3, low + 7.2 - row * 3.8, abs(a - b), 1.7, "w1" if color != "w" else "g2")


def sprout(c, x, y, size=1.0):
    cx, cy = c.at(x, y, 0)
    s = size
    c.raw(f'<path class="stem" d="M{cx:.1f} {cy:.1f}v{-9 * s:.1f}"/><path class="e2" d="M{cx:.1f} {cy - 6 * s:.1f}c{-1 * s:.1f} {-5 * s:.1f} {-5 * s:.1f} {-6 * s:.1f} {-8 * s:.1f} {-5.4 * s:.1f}c{.4 * s:.1f} {3.6 * s:.1f} {3.6 * s:.1f} {6 * s:.1f} {8 * s:.1f} {5.4 * s:.1f}Z"/>'
          f'<path class="e1" d="M{cx:.1f} {cy - 8 * s:.1f}c{.6 * s:.1f} {-5 * s:.1f} {4.4 * s:.1f} {-7 * s:.1f} {8 * s:.1f} {-6.6 * s:.1f}c{0:.1f} {4 * s:.1f} {-3.4 * s:.1f} {7 * s:.1f} {-8 * s:.1f} {6.6 * s:.1f}Z"/>', [(cx - 8 * s, cy - 15 * s), (cx + 8 * s, cy)])


def cooling(c, x, y, z=0, r=22, h=54):
    """냉각탑: 허리가 잘록한 원통."""
    c.disc(x + 5, y + 5, z, r + 1, "sh")
    cuts = [(0, 1), (.2, .88), (.4, .78), (.6, .71), (.8, .7), (1, .76)]
    for (low, one), (high, two) in zip(cuts, cuts[1:]):
        c.cyl(x, y, z + h * low, r * one, h * (high - low), "w", r2=r * two, lid=False)
    c.disc(x, y, z + h, r * .76, "g1")
    c.disc(x, y, z + h, r * .66, "g3")


def heap(c, x, y, r=16, h=14, color="g"):
    """쌓아 둔 원료 더미."""
    c.disc(x + 3, y + 3, 0, r, "sh")
    c.cyl(x, y, 0, r, h, color, r2=1.2)


def tower(c, x, y, w=20, floors=3, step=25):
    """철골 탑과 그 안의 사이클론(시멘트의 예열탑)."""
    shade(c, x, y, w, w)
    post = 1.8
    for at in range(floors):
        z = at * step
        for dx, dy in ((0, 0), (w - post, 0)):
            c.box(x + dx, y + dy, z, post, post, step, "g")
        mid = (x + w / 2, y + w / 2)
        c.cyl(*mid, z + 2, 1.6, step * .4, "b", r2=w * .36, lid=False)
        c.cyl(*mid, z + 2 + step * .4, w * .36, step * .36, "b")
        for dx, dy in ((0, w - post), (w - post, w - post)):
            c.box(x + dx, y + dy, z, post, post, step, "g")
        c.box(x - 1, y - 1, z + step - 2, w + 2, w + 2, 2, "w")


def clock(c, x, y, z, r=17, hour=10, minute=2):
    """세워 둔 시계(왼쪽 앞을 본다)."""
    put = lambda rr, t: (x + rr * math.sin(math.radians(t)), y, z + rr * math.cos(math.radians(t)))
    turns = range(0, 360, 12)
    c.poly([(px, py - 5, pz) for px, py, pz in (put(r, t) for t in turns)], "n3")
    c.poly([put(r, t) for t in turns], "n2")
    c.poly([put(r * .82, t) for t in turns], "w1")
    for t in range(0, 360, 30):
        c.line([put(r * .64, t), put(r * .73, t)], "tick")
    c.line([put(0, 0), put(r * .4, hour * 30)], "hour")
    c.line([put(0, 0), put(r * .6, minute * 30)], "needle")
    c.poly([put(r * .09, t) for t in turns], "n2")
