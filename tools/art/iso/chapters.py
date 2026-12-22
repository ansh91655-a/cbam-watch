"""해설서의 장마다 놓는 삽화. 이름은 "hb-" 뒤에 장의 id를 붙인 것이다."""
from tools.art.iso import parts as p
from tools.art.iso.engine import Canvas, Lift


def overview():
    """제3국의 공장에서 배로 EU의 관문까지."""
    c = Canvas()
    p.island(c, 214, 132, r=22)
    c.poly([(74, 0, .2), (150, 0, .2), (150, 132, .2), (74, 132, .2)], "t1")
    for y in (18, 46, 100, 122):
        c.line([(84 + y % 14, y, .4), (100 + y % 14, y, .4)], "wave")
        c.line([(122 - y % 9, y + 8, .4), (138 - y % 9, y + 8, .4)], "wave")
    p.chimney(c, 14, 20, 0, 58)
    p.smoke(c, 14, 20, 58, .9)
    p.factory(c, 8, 40, 50, 42, 22)
    p.tree(c, 56, 104, .8)
    p.tree(c, 40, 112, .9)
    p.ship(c, 64, 50, 92)
    p.columns(c, 166, 22, 40, 34, 22, n=4)
    p.arrow(c, [(160, 100), (196, 100)])
    p.pin(c, 188, 82)
    return c


def scope():
    """저울 위의 대상 품목."""
    c = Canvas()
    p.island(c, 156, 132, r=20)
    p.weigh(c, 38, 18, 104, 84)
    p.silo(c, 58, 36, 7.4, 11, 42)
    p.tank(c, 80, 34, 7.4, 10, 54)
    p.coil(c, 48, 72, 7.4, 16, 24)
    p.ingots(c, 82, 60, 7.4, rows=(3, 2, 1), color="g")
    p.bag(c, 114, 62, 7.4, w=24, d=16)
    p.bag(c, 114, 80, 7.4, w=24, d=16, mark="y2")
    p.bag(c, 114, 71, 13.4, w=24, d=16)
    c.box(14, 104, 0, 12, 12, 34, "n")
    p.dial(c, 20, 117, 46, 16, .62)
    return c


def roles():
    """등록부를 가운데 두고 이어진 네 주체."""
    c = Canvas()
    p.island(c, 176, 148, r=22)
    for x, y in ((34, 34), (142, 32), (34, 114), (142, 114)):
        c.line([(88, 72, .4), (x, y, .4)], "path")
    p.factory(c, 10, 14, 40, 32, 17, n=2)
    p.columns(c, 128, 12, 34, 30, 18, n=4)
    p.disks(c, 88, 72, 0, 17, 3, 9)
    c.disc(34, 114, .2, 20, "k3")
    p.person(c, 26, 114, "b", 1.15)
    p.shield(c, 33, 118, 2, 22, "y")
    c.disc(142, 114, .2, 20, "k3")
    p.paper(c, 146, 100, 0, 22, 28, lines=4, seal="y2")
    p.person(c, 136, 118, "n", 1.15)
    return c


def cycle():
    """달력과 이어지는 기한."""
    c = Canvas()
    p.island(c, 160, 122, r=20)
    p.calendar(c, 20, 26, 0, 74, 58, mark=(3, 1))
    c.disc(126, 40, 0, 10, "sh")
    c.box(118, 28, 0, 8, 8, 20, "n")
    p.clock(c, 122, 37, 34, 18)
    points = [(24, 92), (58, 92), (92, 92), (126, 92)]
    c.line([(x, y, .4) for x, y in points], "path")
    for at, (x, y) in enumerate(points):
        c.cyl(x, y, 0, 8, 4, "y" if at == 3 else "b")
    p.flag(c, 126, 92, 4, 34)
    return c


def embedded():
    """경계선 안의 사업장: 들어가는 것, 나오는 것, 굴뚝의 배출."""
    c = Canvas()
    p.island(c, 176, 136, r=22)
    c.line([(14, 14, .4), (134, 14, .4), (134, 112, .4), (14, 112, .4)], "bound", close=True)
    p.chimney(c, 40, 26, 0, 66)
    p.smoke(c, 40, 26, 66, 1.1, 5)
    p.chimney(c, 62, 26, 0, 54, 5)
    p.smoke(c, 62, 26, 54, .8)
    p.factory(c, 28, 42, 74, 46, 25, n=4)
    p.heap(c, 24, 126, 10, 9, "n")
    p.arrow(c, [(36, 126), (36, 104)], color="n2", cls="path navy")
    p.arrow(c, [(110, 66), (140, 66)])
    p.coil(c, 148, 66, 0, 11, 18)
    p.coil(c, 148, 92, 0, 11, 18)
    return c


def defaults():
    """값의 표와, 덧붙는 몫(마크업)이 얹힌 막대."""
    c = Canvas()
    p.island(c, 162, 122, r=20)
    p.shade(c, 18, 24, 56, 4)
    c.box(18, 22, 0, 60, 3, 68, "w")
    c.left(18, 25, 56, 60, 12, "b2")
    for row in range(4):
        for col in range(3):
            c.left(22 + col * 18.4, 25, 6 + row * 12, 15, 7.4, "y2" if (row, col) == (2, 1) else "k2")
    for at, (high, extra) in enumerate(((30, 4), (30, 9), (30, 15))):
        x = 88 + at * 22
        p.shade(c, x, 48, 14, 22)
        c.box(x, 48, 0, 14, 22, high, "b")
        c.box(x, 48, high, 14, 22, extra, "y")
    p.stack(c, 28, 60, 0, 34, 42, 4, mark="y2")
    return c


def certificates():
    """인증서 묶음과 해마다 늘어나는 몫."""
    c = Canvas()
    p.island(c, 160, 120, r=20)
    p.shade(c, 18, 28, 44, 56)
    p.stack(c, 18, 28, 0, 44, 56, 15, mark="y2")
    p.bars(c, 78, 30, (12, 22, 34, 48), w=12, d=22, gap=6, colors=("y", "b", "b", "b"))
    p.arrow(c, [(78, 84), (142, 84)])
    p.coin(c, 92, 104, 0, 9, 2)
    return c


def price():
    """경매 가격의 선과 동전."""
    c = Canvas()
    p.island(c, 156, 116, r=20)
    p.shade(c, 20, 30, 88, 4)
    put = p.board(c, 20, 28, 0, 92, 64)
    for v in (.25, .5, .75):
        c.line([put(.06, v), put(.94, v)], "faint")
    steps = [(.08, .3), (.36, .3), (.36, .24), (.62, .24), (.62, .7), (.92, .7)]
    c.poly([put(u, v) for u, v in steps] + [put(.92, .08), put(.08, .08)], "area")
    c.line([put(u, v) for u, v in steps], "gold")
    p.ring(c, "left", put(.92, .7), .2, 0, 0, 3, "y1")
    p.coin(c, 36, 80, 0, 14, 4)
    p.coin(c, 70, 92, 0, 14, 2)
    p.coin(c, 130, 44, 0, 14, 8)
    return c


def carbon_price():
    """생산한 나라에서 낸 금액의 증빙이 인증서를 덜어 낸다."""
    c = Canvas()
    p.island(c, 176, 122, r=20)
    p.factory(c, 12, 16, 44, 34, 18, n=2)
    p.paper(c, 24, 76, 0, 30, 40, lines=5, seal="y2")
    p.coin(c, 72, 70, 0, 12, 5, sign="won")
    p.arrow(c, [(88, 62), (116, 62)])
    p.shade(c, 126, 40, 34, 44)
    p.stack(c, 126, 40, 0, 34, 44, 7, mark="y2")
    c.line([(126, 84, 19), (126, 84, 40), (160, 84, 40), (160, 84, 19)], "ghost")
    c.line([(160, 84, 40), (160, 40, 40), (160, 40, 19)], "ghost")
    c.line([(126, 84, 40), (126, 40, 40), (160, 40, 40)], "ghost")
    return c


def verification():
    """서류를 살피는 돋보기와 확인의 방패."""
    c = Canvas()
    p.island(c, 156, 122, r=20)
    p.paper(c, 22, 24, 0, 54, 72, lines=7)
    p.magnifier(c, 76, 40, 38, 19)
    p.shield(c, 100, 52, 2, 40, "b")
    p.stack(c, 26, 66, 0, 34, 40, 3)
    p.person(c, 92, 98, "y", 1.1)
    return c


def penalties():
    """망치와 경고 표지, 쌓인 동전."""
    c = Canvas()
    p.island(c, 156, 124, r=20)
    p.sign(c, 18, 26, 0, 46)
    p.coin(c, 118, 28, 0, 12, 3)
    p.coin(c, 134, 60, 0, 12, 9)
    p.gavel(c, 78, 64)
    return c


def ahead():
    """해마다 줄어드는 무상할당의 몫과 늘어나는 의무."""
    c = Canvas()
    p.island(c, 176, 116, r=20)
    for at, own in enumerate((4, 10, 19, 33, 48)):
        x = 18 + at * 28
        p.shade(c, x, 26, 17, 28)
        c.box(x, 26, 0, 17, 28, own, "b")
        if own < 48:
            c.box(x, 26, own, 17, 28, 48 - own, "y")
    points = [(20, 88), (62, 88), (104, 88), (146, 88)]
    c.line([(x, y, .4) for x, y in points], "path")
    for x, y in points:
        c.cyl(x, y, 0, 6, 3, "n")
    p.flag(c, 146, 88, 3, 32)
    return c


def uk():
    """섬의 항구와 크레인, 파운드 동전."""
    c = Canvas()
    c.slab(-5, -5, -14, 206, 146, 5, 26, "j")
    c.slab(0, 0, -9, 196, 136, 9, 22, "t")
    c.slab(10, 10, 0, 88, 112, 5, 16, "k")
    for x, y in ((120, 18), (150, 34), (128, 120), (168, 112), (160, 124)):
        c.line([(x, y, .4), (x + 16, y, .4)], "wave")
    p_up = 5
    c.box(20, 22, p_up, 34, 26, 26, "w", top="b")
    p.windows(c, "left", 48, 24, p_up + 7, 3, 2, 6, 6, 4, 4, lit=((0, 1),))
    p.windows(c, "right", 54, 26, p_up + 7, 2, 2, 6, 6, 5, 4, "s3")
    p.coin(c, 40, 80, p_up, 14, 6, sign="pound")
    p.coin(c, 34, 106, p_up, 11, 2, sign="pound")
    p.container(c, 64, 96, p_up, "b", 24)
    p.container(c, 64, 96, p_up + 9, "y", 24)
    p.crane(Lift(c, p_up), 66, 22, 54, 44)
    p.ship(c, 106, 66, 84)
    return c


SCENES = {"hb-overview": overview, "hb-scope": scope, "hb-roles": roles, "hb-cycle": cycle, "hb-embedded": embedded, "hb-defaults": defaults,
          "hb-certificates": certificates, "hb-price": price, "hb-carbon-price": carbon_price, "hb-verification": verification,
          "hb-penalties": penalties, "hb-ahead": ahead, "hb-uk": uk}
