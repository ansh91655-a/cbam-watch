"""작은 삽화. 관계도와 공정 그림의 칸, 차례의 칸에 놓는다(화면에서 60~80px). 이름은 "spot-" 뒤에 물건의 이름을 붙인 것이다.

모두 같은 크기의 받침 위에 물건 하나만 놓고, 같은 크기의 틀(BOX)로 자른다. 그래서 나란히 놓아도 크기와 높이가 맞는다.
물건은 제 좌표에서 그린 뒤 줄여서 받침 가운데에 얹는다(put).
"""
from tools.art.iso import parts as p
from tools.art.iso.engine import Canvas, _num

BASE = 52                       # 받침 한 변
BOX = (-50, -46, 100, 106)      # 모든 작은 삽화가 함께 쓰는 틀


class Spot:
    """받침과 물건을 겹친 그림. scenes의 다른 장면처럼 svg()로 (viewBox, 글)을 돌려준다."""
    def __init__(self, inner, w, d, scale, color="k", dy=0):
        ground = Canvas()
        p.island(ground, BASE, BASE, r=13, h=6, color=color)
        cx, cy = inner.at(w / 2, d / 2, 0)
        self.body = "".join(ground.out) + f'<g transform="translate({_num(-cx * scale)} {_num(BASE / 2 - cy * scale + dy)}) scale({_num2(scale)})">{"".join(inner.out)}</g>'

    def svg(self):
        return " ".join(str(one) for one in BOX), self.body


def _num2(value):
    return f"{value:.2f}".rstrip("0").rstrip(".")


def put(w, d, scale=1.0, dy=0):
    """물건 하나를 그리는 함수를 작은 삽화로 만든다. w와 d는 물건이 차지하는 바닥의 크기다."""
    def wrap(draw):
        def scene():
            inner = Canvas()
            draw(inner)
            return Spot(inner, w, d, scale, dy=dy)
        scene.__doc__ = draw.__doc__
        return scene
    return wrap


# ── 사람과 기관 ──
@put(62, 44, .72)
def operator(c):
    """제3국의 사업자: 공장."""
    p.factory(c, 0, 0, 62, 44, 26, n=3)
    p.chimney(c, 12, 10, 26, 34, 5)
    p.smoke(c, 12, 10, 62, .8, 3)


@put(44, 44, .8)
def declarant(c):
    """승인된 CBAM 신고인: 사무실과 사람."""
    p.office(c, 2, 0, 30, 28, 4, lit=((1, 1), (0, 2)))
    p.person(c, 34, 36, "b", 1.15)
    p.person(c, 16, 40, "y", 1.0)


@put(44, 40, .86, dy=4)
def verifier(c):
    """검증기관: 서류를 살피는 돋보기."""
    p.paper(c, 4, 18, 0, 34, 46, lines=5, head="b2")
    p.magnifier(c, 34, 34, 16, 13)


@put(44, 40, .86, dy=4)
def accreditor(c):
    """국가인정기구: 인정을 뜻하는 방패."""
    p.columns(c, 0, 0, 46, 24, 20, 4)
    p.shield(c, 24, 36, 12, 24, "b", "check")


@put(70, 46, .7)
def authority(c):
    """관할당국: 기둥이 늘어선 청사."""
    p.columns(c, 0, 0, 70, 46, 32, 5)


@put(40, 40, .74)
def commission(c):
    """EU 집행위원회: 높은 청사."""
    p.office(c, 0, 0, 40, 28, 7, lit=((1, 1), (2, 4), (0, 3)))
    p.office(c, 4, 28, 24, 14, 3, lit=((1, 1),))


@put(48, 44, .82)
def customs(c):
    """세관당국: 컨테이너와 차단기."""
    p.container(c, 0, 4, 0, "b", 26)
    p.container(c, 0, 4, 11, "y", 26)
    p.container(c, 0, 20, 0, "w", 26)
    c.box(38, 34, 0, 6, 6, 20, "n")
    c.box(4, 36, 15, 36, 2.4, 3, "w")
    for at in range(4):
        c.left(8 + at * 9, 38.4, 15, 4.5, 3, "r2")


@put(40, 40, .84)
def registry(c):
    """CBAM 등록부: 포개 놓은 저장 장치와 표."""
    p.disks(c, 16, 18, 0, 18, 3, 13)
    p.board(c, 8, 42, 6, 32, 22)


@put(60, 60, .74)
def importer(c):
    """EU의 수입자: 상자를 들인 창고."""
    c.box(0, 0, 0, 56, 34, 24, "w")
    c.gable(0, 0, 24, 56, 34, 11, "b", "w")
    c.left(20, 34, 0, 18, 16, "n2")
    p.carton(c, 34, 38, 0, 18, 16, 13)
    p.carton(c, 8, 42, 0, 15, 14, 11)


@put(110, 34, .5, dy=2)
def ship(c):
    """바닷길로 옮기는 제품."""
    p.ship(c, 0, 4)


# ── 서류와 돈 ──
@put(38, 34, .9, dy=5)
def report(c):
    """배출량 보고서."""
    p.paper(c, 8, 10, 0, 32, 44, lines=5, head="n2", color="g")
    p.paper(c, 0, 22, 0, 32, 44, lines=5, head="b2")


@put(38, 30, .92, dy=5)
def declaration(c):
    """CBAM 신고서: 표시를 한 서류."""
    p.paper(c, 2, 16, 0, 36, 48, lines=4, head="b2", seal="e2")


@put(40, 34, .92, dy=5)
def certificate(c):
    """CBAM 인증서: 금빛 도장이 있는 증서."""
    p.paper(c, 7, 8, 0, 34, 40, lines=3, head="y2", color="g")
    p.paper(c, 0, 20, 0, 34, 40, lines=3, head="y2", seal="y2")


@put(46, 40, .84)
def law(c):
    """법령: 법령집과 의사봉."""
    p.books(c, 0, 0, 0, ("b", "y", "n"), 44, 30, 9)
    p.gavel(c, 8, 12, 27)


@put(38, 34, .92)
def coins(c):
    """동전 더미."""
    p.coin(c, 12, 10, 0, 11, 5, 4.6)
    p.coin(c, 28, 24, 0, 11, 3, 4.6)
    p.coin(c, 8, 28, 0, 8, 2, 4)


@put(44, 30, .88)
def price(c):
    """가격의 움직임: 막대와 동전."""
    p.bars(c, 2, 4, (14, 22, 18, 32), 8, 8, 3)
    p.coin(c, 34, 26, 0, 10, 3, 4)


@put(54, 24, .84, dy=6)
def schedule(c):
    """달력."""
    p.calendar(c, 0, 14, 0, 50, 42)


@put(50, 74, .56)
def estimate(c):
    """계산기."""
    p.calculator(c, 0, 0, 0)


@put(44, 24, .96, dy=6)
def shield(c):
    """확인과 보호."""
    p.shield(c, 20, 14, 2, 38, "b", "check")


@put(40, 40, .9)
def scale(c):
    """무게를 다는 저울."""
    p.weigh(c, 0, 0, 44, 40)
    p.carton(c, 10, 8, 10, 22, 20, 17)


@put(44, 34, .8)
def archive(c):
    """기록 보관함."""
    p.cabinet(c, 0, 0, 0, 40, 32, 52)


# ── 원료와 연료 ──
@put(40, 36, .96)
def ore(c):
    """철광석 더미."""
    p.heap(c, 20, 16, 19, 22, "r")
    p.heap(c, 32, 30, 10, 11, "r")


@put(40, 36, .96)
def coal(c):
    """석탄과 코크스 더미."""
    p.heap(c, 20, 16, 19, 22, "n")
    p.heap(c, 32, 30, 10, 11, "n")


@put(40, 36, .96)
def stone(c):
    """석회석 더미."""
    p.heap(c, 20, 16, 19, 22, "g")
    p.heap(c, 32, 30, 10, 11, "w")


@put(40, 36, .96)
def clay(c):
    """점토 더미."""
    p.heap(c, 20, 16, 19, 20, "o")
    p.heap(c, 32, 30, 10, 11, "p")


@put(40, 40, .92)
def scrap(c):
    """모아 둔 스크랩."""
    p.heap(c, 20, 18, 19, 14, "g")
    for x, y, z, color in ((8, 14, 8, "b"), (20, 8, 13, "g"), (24, 22, 9, "r"), (12, 26, 5, "w"), (28, 12, 8, "n")):
        c.box(x, y, z, 9, 8, 6, color)


@put(60, 44, .72)
def gas(c):
    """천연가스 저장탱크."""
    p.sphere(c, 16, 18, 0, 17, "y")
    p.sphere(c, 46, 26, 0, 15, "y")


@put(40, 40, .66)
def power(c):
    """송전탑."""
    p.pylon(c, 20, 20, 84)


@put(30, 30, .8)
def water(c):
    """물탱크."""
    p.silo(c, 15, 15, 0, 15, 34, "s", 7, "b")


# ── 철강 ──
@put(46, 40, .86)
def sinter(c):
    """소결광: 덩이로 뭉친 광석과 컨베이어."""
    c.box(0, 0, 0, 34, 20, 20, "w")
    c.saw(0, 0, 20, 34, 20, 8, 2, "b", "w")
    p.heap(c, 34, 30, 13, 14, "r")
    p.heap(c, 14, 32, 9, 9, "o")


@put(40, 40, .62)
def blast(c):
    """고로."""
    c.disc(22, 22, 0, 22, "sh")
    c.cyl(20, 20, 0, 20, 12, "n")
    c.cyl(20, 20, 12, 15, 24, "g", r2=20, lid=False)
    c.cyl(20, 20, 36, 20, 6, "y", lid=False)
    c.cyl(20, 20, 42, 20, 32, "g", r2=11, lid=False)
    c.cyl(20, 20, 74, 11, 8, "n")
    c.pipe([(20, 20, 84), (20, 20, 96), (46, 20, 96), (46, 20, 30)], "g3")
    p.silo(c, 48, 22, 0, 8, 46, "w", 7)
    c.pipe([(34, 32, 4), (46, 40, 4)], "r2")


@put(36, 36, .72)
def dri(c):
    """직접환원 설비: 높은 탑."""
    p.tower(c, 6, 4, 20, 3, 22)
    p.silo(c, 34, 30, 0, 7, 34, "g", 6)


@put(44, 40, .84)
def furnace(c):
    """제강로: 쇳물을 담은 노."""
    c.disc(20, 20, 0, 20, "sh")
    c.cyl(20, 18, 4, 13, 10, "n", r2=18, lid=False)
    c.cyl(20, 18, 14, 18, 14, "g", lid=False)
    c.cyl(20, 18, 28, 18, 10, "g", r2=11, lid=False)
    c.disc(20, 18, 38, 11, "n1")
    c.disc(20, 18, 38.6, 8, "r1")
    c.disc(20, 18, 39, 4.6, "y1")
    c.box(-2, 16, 0, 5, 6, 26, "b")
    c.box(37, 16, 0, 5, 6, 26, "b")


@put(44, 40, .84)
def arc(c):
    """전기로: 전극 셋을 꽂은 노."""
    c.disc(20, 20, 0, 20, "sh")
    c.cyl(20, 18, 0, 18, 16, "g", lid=False)
    c.cyl(20, 18, 16, 18, 5, "b", lid=False)
    c.cyl(20, 18, 21, 18, 6, "g", r2=13)
    for x, y in ((15, 13), (25, 15), (17, 22)):
        c.cyl(x, y, 25, 2.6, 26, "n")
    c.box(36, 30, 0, 9, 9, 3, "n")
    c.flat(37, 31, 3.2, 7, 7, "r1")


@put(50, 46, .78)
def coil(c):
    """압연한 철강 제품."""
    p.coil(c, 4, 12, 0, 12, 23)
    p.coil(c, 4, 38, 0, 12, 23)
    p.coil(c, 32, 26, 0, 12, 23)


@put(44, 36, .92)
def alloy(c):
    """합금철."""
    p.ingots(c, 2, 4, 0, rows=(3, 2, 1), color="n")


@put(46, 42, .8)
def screws(c):
    """강봉과 나사."""
    for x, y, z in ((4, 6, 4), (4, 14, 4), (4, 22, 4), (4, 10, 11), (4, 18, 11), (4, 14, 18)):
        c.roll(x, y, z, 3.8, 40, "g", axis="x", face="g1")
    for x, y in ((14, 38), (28, 42), (40, 34)):
        c.cyl(x, y, 0, 5, 4, "b")
        c.cyl(x, y, 4, 2.4, 10, "g")


# ── 알루미늄 ──
@put(58, 44, .72)
def smelter(c):
    """전해조."""
    for at in range(4):
        c.box(at * 15, 6, 0, 12, 34, 12, "n")
        c.flat(at * 15 + 1.5, 8, 12.3, 9, 30, "r1")
        for row in range(3):
            c.box(at * 15 + 3, 10 + row * 10, 13, 6, 6, 9, "g")
    c.pipe([(4, 2, 30), (54, 2, 30)], "y2")
    for at in range(4):
        c.line([(at * 15 + 6, 2, 30), (at * 15 + 6, 22, 24)], "steel")


@put(44, 36, .92)
def ingot(c):
    """알루미늄 괴."""
    p.ingots(c, 2, 4, 0, rows=(3, 2, 1), color="g")


@put(50, 44, .8)
def melter(c):
    """재생 용해로."""
    c.box(0, 4, 0, 36, 30, 26, "g", top="b")
    c.left(8, 34, 6, 18, 11, "r1")
    c.left(11, 34, 6, 12, 7, "y1")
    p.chimney(c, 28, 10, 26, 26, 4.5, bands=False)
    c.box(38, 32, 0, 12, 10, 5, "n")
    c.flat(39.4, 33.4, 5.2, 9, 7, "r1")


@put(48, 44, .82)
def profile(c):
    """알루미늄 압출재와 판."""
    for at in range(3):
        c.box(0, 4 + at * 11, 0, 44, 8, 3.4, "g")
        c.box(0, 4 + at * 11, 3.4, 44, 2.4, 8, "g")
        c.box(0, 9.6 + at * 11, 3.4, 44, 2.4, 8, "g")
    c.box(4, 6, 12, 38, 26, 2.4, "s")
    c.box(6, 8, 15, 34, 22, 2.4, "s")


@put(40, 36, .92)
def alumina(c):
    """알루미나."""
    p.heap(c, 18, 14, 18, 20, "w")
    p.bag(c, 24, 26, 0, "s", 20, 13, 8, "b2")


# ── 시멘트 ──
@put(70, 40, .64)
def kiln(c):
    """회전 가마."""
    for at in (8, 34, 58):
        c.box(at, 12, 0, 7, 16, 12, "g")
    c.roll(0, 20, 24, 10, 72, "o", axis="x")
    for at in (10, 36, 60):
        c.roll(at, 20, 24, 11, 4, "n", axis="x", face="none")
    c.roll(72, 20, 24, 8, 2, "r", axis="x", face="r1")
    p.tower(c, -14, 8, 18, 3, 20)


@put(44, 40, .86)
def clinker(c):
    """클링커 알갱이."""
    p.heap(c, 20, 18, 20, 16, "g")
    for x, y, z, r in ((12, 24, 6, 5), (24, 30, 4, 5.4), (30, 18, 7, 5), (20, 12, 14, 4.6), (18, 20, 13, 5.2), (34, 32, 3, 4.4)):
        c.ball(x, y, z, r, "g")


@put(50, 40, .8)
def mill(c):
    """시멘트 분쇄기."""
    for at in (4, 34):
        c.box(at, 6, 0, 8, 20, 10, "n")
    c.roll(0, 16, 22, 13, 44, "b", axis="x")
    for at in (8, 34):
        c.roll(at, 16, 22, 14, 4, "y", axis="x", face="none")
    p.heap(c, 30, 36, 9, 8, "g")


@put(44, 40, .84)
def cement(c):
    """시멘트 포대."""
    c.box(0, 2, 0, 44, 32, 4, "o")
    for level in range(4):
        for at in range(2):
            p.bag(c, 1, 4 + at * 14, 4 + level * 6, "w", 20, 13, 6, "b2" if (level + at) % 2 else "y2")
            p.bag(c, 22, 4 + at * 14, 4 + level * 6, "w", 20, 13, 6, "y2" if (level + at) % 2 else "b2")


# ── 비료와 수소 ──
@put(50, 34, .62)
def ammonia(c):
    """암모니아 합성탑."""
    for at, high in enumerate((66, 80)):
        x = 8 + at * 22
        c.disc(x + 3, 16, 0, 9, "sh")
        c.cyl(x, 13, 0, 8, high, "w")
        for band in (.3, .62):
            c.cyl(x, 13, high * band, 8.3, 4, "b", lid=False)
        c.cyl(x, 13, high, 8, 6, "g", r2=2.4)
    p.sphere(c, 48, 26, 0, 14, "w")
    c.pipe([(8, 22, 30), (30, 22, 30)], "y2")


@put(40, 36, .74)
def nitric(c):
    """질산 흡수탑."""
    c.disc(17, 17, 0, 13, "sh")
    c.cyl(14, 14, 0, 12, 60, "w")
    for band in (12, 28, 44):
        c.cyl(14, 14, band, 12.3, 4, "r", lid=False)
    c.cyl(14, 14, 60, 12, 6, "g", r2=4)
    p.tank(c, 30, 30, 0, 7, 20, "w", "x", "r")


@put(44, 40, .84)
def urea(c):
    """요소 알갱이와 저장고."""
    p.silo(c, 14, 10, 0, 11, 34, "w", 9, "e")
    p.heap(c, 32, 28, 13, 13, "w")


@put(44, 40, .84)
def fertiliser(c):
    """비료 포대와 새싹."""
    c.box(0, 2, 0, 28, 32, 4, "o")
    for level in range(3):
        for at in range(2):
            p.bag(c, 1, 4 + at * 14, 4 + level * 6, "w", 25, 13, 6, "e2" if (level + at) % 2 else "y2")
    p.sprout(c, 38, 14, 1.5)
    p.sprout(c, 38, 30, 1.3)


@put(48, 44, .78)
def reformer(c):
    """개질기: 관이 늘어선 가열로."""
    c.box(0, 4, 0, 40, 28, 34, "w", top="b")
    for at in range(5):
        c.left(3.4 + at * 7.4, 32, 5, 4, 24, "r1" if at % 2 else "y1")
    p.chimney(c, 32, 12, 34, 24, 4.4, bands=False)
    c.pipe([(4, 38, 6), (44, 38, 6)], "b2")


@put(56, 40, .74)
def cracker(c):
    """분해로와 정제탑."""
    c.box(0, 6, 0, 26, 26, 28, "w", top="b")
    c.left(5, 32, 5, 16, 10, "r1")
    p.chimney(c, 12, 16, 28, 22, 4.4, bands=False)
    for at, high in enumerate((50, 38)):
        c.cyl(38 + at * 14, 18, 0, 5.6, high, "w")
        c.cyl(38 + at * 14, 18, high * .5, 5.9, 4, "y", lid=False)
        c.cyl(38 + at * 14, 18, high, 5.6, 4, "g", r2=2)


@put(56, 40, .78)
def electrolyser(c):
    """물 전해조."""
    c.box(0, 0, 0, 56, 38, 5, "g")
    for at in range(4):
        c.box(4 + at * 13, 4, 5, 9, 30, 20, "b" if at % 2 else "w")
        c.left(5.6 + at * 13, 34, 10, 6, 10, "s2")


@put(64, 40, .7)
def hydrogen(c):
    """수소 저장탱크."""
    p.tank(c, 2, 8, 0, 10, 56)
    p.tank(c, 2, 32, 0, 10, 56)


# ── 전력 ──
@put(56, 50, .58)
def plant(c):
    """화력 발전소."""
    p.cooling(c, 18, 18, 0, 20, 52)
    p.smoke(c, 18, 18, 54, 1.1, 3)
    p.factory(c, 26, 34, 40, 28, 18, n=2)


@put(44, 40, .7)
def renewable(c):
    """풍력과 태양광."""
    p.turbine(c, 10, 8, 66, 24, 14)
    p.solar(c, 20, 18, 34, 18, 12)
    p.solar(c, 4, 36, 34, 18, 12)


@put(40, 40, .84)
def consumer(c):
    """EU의 전력망으로 들어가는 전력."""
    p.office(c, 0, 0, 24, 22, 4, lit=((0, 1), (1, 2), (1, 0)))
    p.office(c, 26, 14, 18, 18, 2, lit=((0, 1),))
    p.tree(c, 14, 36, .9)


# ── 배출 ──
@put(44, 40, .8)
def emission(c):
    """굴뚝에서 나오는 배출."""
    c.box(0, 6, 0, 40, 28, 14, "w", top="b")
    p.chimney(c, 10, 18, 14, 30, 6)
    p.chimney(c, 28, 18, 14, 22, 6)
    p.smoke(c, 10, 18, 46, 1.0, 4)
    p.smoke(c, 28, 18, 38, .8, 3)


@put(50, 44, .74)
def zero(c):
    """배출이 적은 생산."""
    p.factory(c, 0, 0, 50, 34, 20, n=3, roof="e")
    p.tree(c, 12, 42, 1.0)
    p.tree(c, 36, 44, .8)


SCENES = {f"spot-{draw}": scene for draw, scene in {
    "operator": operator, "declarant": declarant, "verifier": verifier, "accreditor": accreditor, "authority": authority, "commission": commission,
    "customs": customs, "registry": registry, "importer": importer, "ship": ship,
    "report": report, "declaration": declaration, "certificate": certificate, "law": law, "coins": coins, "price": price, "schedule": schedule,
    "estimate": estimate, "shield": shield, "scale": scale, "archive": archive,
    "ore": ore, "coal": coal, "stone": stone, "clay": clay, "scrap": scrap, "gas": gas, "power": power, "water": water,
    "sinter": sinter, "blast": blast, "dri": dri, "furnace": furnace, "arc": arc, "coil": coil, "alloy": alloy, "screws": screws,
    "smelter": smelter, "ingot": ingot, "melter": melter, "profile": profile, "alumina": alumina,
    "kiln": kiln, "clinker": clinker, "mill": mill, "cement": cement,
    "ammonia": ammonia, "nitric": nitric, "urea": urea, "fertiliser": fertiliser,
    "reformer": reformer, "cracker": cracker, "electrolyser": electrolyser, "hydrogen": hydrogen,
    "plant": plant, "renewable": renewable, "consumer": consumer, "emission": emission, "zero": zero,
}.items()}
