"""여섯 부문의 삽화. 이름은 "sector-" 뒤에 부문의 key를 붙인 것이다. 설비의 모양은 알아볼 만큼만 간추린다."""
from tools.art.iso import parts as p
from tools.art.iso.engine import Canvas


def steel():
    """고로와 열풍로, 제강 공장, 압연한 코일."""
    c = Canvas()
    p.island(c, 180, 132, r=20)
    c.disc(42, 42, 0, 22, "sh")
    c.cyl(38, 38, 0, 20, 12, "n")
    c.cyl(38, 38, 12, 15, 26, "g", r2=20, lid=False)
    c.cyl(38, 38, 38, 20, 6, "y", lid=False)
    c.cyl(38, 38, 44, 20, 34, "g", r2=11, lid=False)
    c.cyl(38, 38, 78, 11, 8, "n")
    c.pipe([(38, 38, 88), (38, 38, 104), (78, 38, 104), (78, 38, 66)], "g3")
    for at in (0, 1, 2):
        p.silo(c, 82 + at * 20, 32, 0, 8, 52, "w", 7)
    c.pipe([(52, 54, 8), (76, 54, 8), (76, 44, 8)], "r2")
    p.factory(c, 16, 78, 62, 36, 22, n=3)
    c.poly([(78, 88, .5), (102, 88, .5), (102, 102, .5), (78, 102, .5)], "r1")
    c.poly([(82, 91, .8), (102, 91, .8), (102, 99, .8), (82, 99, .8)], "y1")
    p.coil(c, 116, 66, 0, 12, 23)
    p.coil(c, 116, 94, 0, 12, 23)
    p.coil(c, 146, 80, 0, 12, 23)
    p.smoke(c, 38, 38, 108, .9)
    return c


def aluminium():
    """전해조가 늘어선 공장과 주괴, 압연 코일."""
    c = Canvas()
    p.island(c, 180, 132, r=20)
    for at in range(2):
        p.silo(c, 26 + at * 24, 24, 0, 10, 44, "w", 8)
    c.pipe([(38, 24, 46), (72, 24, 46), (72, 40, 34)], "w3")
    p.shade(c, 16, 46, 96, 34)
    c.box(16, 46, 0, 96, 34, 20, "w")
    c.gable(16, 46, 20, 96, 34, 13, "b", "w")
    for at in range(6):
        c.box(21 + at * 15, 80, 0, 11, 6, 9, "n")
        c.left(23 + at * 15, 86, 3, 7, 3.4, "r1")
        c.box(24 + at * 15, 81.4, 9, 5, 3, 5, "g")
    p.ingots(c, 122, 26, 0, rows=(3, 2, 1), color="g")
    p.ingots(c, 148, 26, 0, rows=(3, 2, 1), color="g")
    p.coil(c, 124, 84, 0, 13, 24, "g")
    p.coil(c, 124, 112, 0, 13, 24, "g")
    p.tree(c, 24, 116, .9)
    p.tree(c, 42, 120, .7)
    return c


def cement():
    """예열탑과 회전 가마, 저장고, 포대."""
    c = Canvas()
    p.island(c, 186, 132, r=20)
    p.tower(c, 14, 28, 22, 3, 27)
    for at in (54, 92, 128):
        c.box(at, 32, 0, 7, 16, 12, "g")
    c.roll(40, 40, 24, 9, 104, "o", axis="x")
    for at in (56, 94, 130):
        c.roll(at, 40, 24, 10, 4, "n", axis="x", face="none")
    c.roll(143, 40, 24, 7, 2, "r", axis="x", face="r1")
    c.box(146, 24, 0, 24, 32, 34, "w", top="b")
    p.windows(c, "left", 56, 150, 8, 2, 2, 6, 6, 5, 5)
    for at in range(3):
        p.silo(c, 32 + at * 26, 88, 0, 11, 40, "w", 9)
    c.box(116, 84, 0, 44, 32, 4, "o")
    for level in range(3):
        for at in range(2):
            p.bag(c, 118, 86 + at * 14, 4 + level * 6, "w", 20, 13, 6, "b2" if (level + at) % 2 else "y2")
            p.bag(c, 139, 86 + at * 14, 4 + level * 6, "w", 20, 13, 6, "y2" if (level + at) % 2 else "b2")
    p.smoke(c, 25, 39, 84, .8)
    return c


def fertilisers():
    """합성탑과 공 모양 탱크, 비료 포대와 밭."""
    c = Canvas()
    p.island(c, 180, 132, r=20)
    for at, high in enumerate((74, 60, 84)):
        x = 26 + at * 24
        c.disc(x + 3, 30, 0, 9, "sh")
        c.cyl(x, 27, 0, 8, high, "w")
        for band in (.3, .62):
            c.cyl(x, 27, high * band, 8.3, 4, "b", lid=False)
        c.cyl(x, 27, high, 8, 6, "g", r2=2.4)
    c.pipe([(26, 36, 40), (50, 36, 40), (50, 36, 22), (74, 36, 22)], "y2")
    p.sphere(c, 112, 34, 0, 18, "w")
    p.sphere(c, 150, 34, 0, 18, "w")
    p.factory(c, 18, 62, 56, 34, 20, n=3)
    c.box(92, 74, 0, 30, 34, 4, "o")
    for level in range(3):
        p.bag(c, 94, 76, 4 + level * 6, "w", 26, 14, 6, "y2" if level % 2 else "e2")
        p.bag(c, 94, 91, 4 + level * 6, "w", 26, 14, 6, "e2" if level % 2 else "y2")
    c.flat(134, 66, .3, 36, 52, "o1")
    for row in range(4):
        c.flat(134, 68 + row * 13, .4, 36, 6, "o2")
        for col in range(3):
            p.sprout(c, 141 + col * 11, 71 + row * 13, .8)
    return c


def hydrogen():
    """전해조와 저장탱크, 재생에너지 설비."""
    c = Canvas()
    p.island(c, 180, 132, r=20)
    p.turbine(c, 26, 22, 74, 24, 12)
    p.solar(c, 50, 18, 34, 20)
    p.solar(c, 88, 18, 34, 20)
    p.shade(c, 18, 56, 58, 40)
    c.box(18, 56, 0, 58, 40, 5, "g")
    for at in range(4):
        c.box(22 + at * 13, 60, 5, 9, 30, 20, "b" if at % 2 else "w")
        c.left(23.6 + at * 13, 90, 10, 6, 10, "s2")
    c.pipe([(76, 72, 14), (96, 72, 14)], "b2")
    p.tank(c, 98, 58, 0, 11, 62)
    p.tank(c, 98, 88, 0, 11, 62)
    p.sphere(c, 152, 26, 0, 15, "w")
    p.tree(c, 26, 116, .9)
    p.tree(c, 44, 120, .75)
    p.truck(c, 164, 74, "w", "b")
    return c


def electricity():
    """발전소에서 송전탑으로 이어지는 전력."""
    c = Canvas()
    p.island(c, 190, 132, r=20)
    p.cooling(c, 38, 34, 0, 22, 54)
    p.smoke(c, 38, 34, 56, 1.3, 4)
    p.cooling(c, 88, 28, 0, 18, 46)
    p.smoke(c, 88, 28, 48, 1.0, 4)
    p.factory(c, 14, 74, 52, 36, 20, n=3)
    one = p.pylon(c, 104, 92, 84)
    two = p.pylon(c, 166, 92, 84)
    near = p.wires(c, [(66, 92, 22)] * 2, [one[0], one[2]], 6)
    p.wires(c, one, two, 8)
    p.turbine(c, 150, 26, 66, 22, 40)
    p.solar(c, 116, 108, 34, 16, 11)
    return c


SCENES = {"sector-steel": steel, "sector-aluminium": aluminium, "sector-cement": cement, "sector-fertilisers": fertilisers,
          "sector-hydrogen": hydrogen, "sector-electricity": electricity}
