"""메뉴의 머리에 놓는 삽화. 이름은 화면의 이름과 같다. 해설서의 장이나 부문에 알맞은 그림이 있으면 그것을 함께 쓴다(js/ui/art.js의 표)."""
from tools.art.iso import parts as p
from tools.art.iso.engine import Canvas, Lift


def news():
    """소식판과 접은 신문."""
    c = Canvas()
    p.island(c, 156, 120, r=20)
    p.shade(c, 20, 26, 76, 4)
    c.box(20, 24, 0, 80, 3, 68, "w")
    c.left(20, 27, 58, 80, 10, "b2")
    c.left(26, 27, 28, 32, 24, "s1")
    c.poly([(26, 27, 28), (38, 27, 42), (46, 27, 34), (52, 27, 40), (58, 27, 32), (58, 27, 28)], "b1")
    p.ring(c, "left", (34, 27, 46), 0, 0, 0, 3, "y2")
    for row in range(5):
        c.left(63, 27, 46 - row * 5, 31 if row != 4 else 18, 2.2, "g2")
    for row in range(3):
        c.left(26, 27, 20 - row * 5, 68 if row != 2 else 44, 2.2, "g2")
    for at in range(4):
        c.box(94 + at % 2, 58, at * 3.4, 46, 40, 2.8, "w")
    c.flat(99, 63, 13, 36, 6, "n2")
    c.flat(99, 73, 13, 16, 18, "s2")
    for row in range(4):
        c.flat(118, 73 + row * 5, 13, 17, 2, "g2")
    p.pin(c, 48, 84)
    return c


def report():
    """세워 둔 표 계산 시트(노란 칸과 초록 칸, 아래의 시트 이름표), 그 앞의 공장과 확인을 마친 보고서."""
    c = Canvas()
    p.island(c, 172, 128, r=20)
    p.shade(c, 26, 20, 104, 5)
    c.box(26, 20, 0, 104, 4, 78, "w")                               # 시트: 머리줄, 줄 번호, 칸
    c.left(26, 24.2, 70, 104, 8, "b2")
    for col in range(5):
        c.left(43 + col * 17.4, 24.4, 72.6, 8, 2.8, "w1")
    c.left(26, 24.2, 11, 10, 59, "k2")
    tones = {(0, 0): "y1", (1, 0): "y1", (2, 0): "y1", (0, 1): "y1", (1, 1): "y1", (0, 2): "y1", (2, 2): "y1", (1, 3): "y1", (4, 0): "e1", (4, 1): "e1", (3, 2): "e1", (4, 2): "e1", (4, 3): "e1", (3, 4): "e1", (4, 4): "e1"}
    for row in range(5):
        z = 59 - row * 11.6
        c.left(29, 24.4, z + 3, 4, 3, "g3")
        for col in range(5):
            c.left(37.6 + col * 18.2, 24.4, z, 16.6, 10, tones.get((col, row), "s1" if (col + row) % 2 else "w2"))
            if (col, row) in tones:
                c.left(40.4 + col * 18.2, 24.6, z + 3.8, 9.5 if (col + row) % 2 else 7, 2.4, "n2" if tones[(col, row)] == "y1" else "e3")
    for at, tone in enumerate(("y2", "b2", "g2", "g2", "g2")):      # 시트 이름표
        c.left(30 + at * 17, 24.4, 3, 14.6, 6.4, tone)
    p.factory(c, 20, 56, 60, 40, 22, n=3)
    p.chimney(c, 32, 64, 22, 30, r=5)
    p.smoke(c, 32, 64, 54, size=.62, count=3)
    p.stack(c, 104, 70, 0, 36, 44, 4, mark="y2")
    p.tree(c, 152, 44, 1.05)
    p.tree(c, 148, 62, .8)
    return c


def rules():
    """양팔저울과 법령집, 도장이 찍힌 문서."""
    c = Canvas()
    p.island(c, 160, 122, r=20)
    p.paper(c, 18, 22, 0, 46, 62, lines=6, seal="y2")
    p.balance(c, 108, 50, 0, 66, 28)
    p.books(c, 24, 68, 0, ("b", "y"), 44, 32, 9)
    return c


def procedure():
    """의회와 기관 사이를 오가는 문서의 길."""
    c = Canvas()
    p.island(c, 178, 130, r=20)
    p.columns(c, 20, 18, 58, 38, 28, n=5)
    p.columns(c, 122, 20, 40, 32, 22, n=4, roof="n")
    points = [(30, 98), (66, 98), (102, 98), (138, 98)]
    c.line([(x, y, .4) for x, y in points], "path")
    for at, (x, y) in enumerate(points):
        c.cyl(x, y, 0, 8, 4, "y" if at == 3 else "b")
    p.paper(c, 24, 97, 4, 13, 17, lines=3)
    p.flag(c, 138, 98, 4, 30)
    return c


def laws():
    """펼친 법령집과 책 더미."""
    c = Canvas()
    p.island(c, 172, 128, r=20)
    p.books(c, 18, 16, 0, ("n", "b", "y", "w"), 50, 34, 10)
    top = p.openbook(c, 44, 60, 0, 104, 56)
    p.magnifier(c, 128, 76, 34, 15)
    return c


def docs():
    """서류함과 꺼내 놓은 문서."""
    c = Canvas()
    p.island(c, 156, 124, r=20)
    p.cabinet(c, 20, 18, 0, 46, 32, 72, 3, 1)
    p.cabinet(c, 70, 18, 0, 46, 32, 72, 3, 2)
    p.stack(c, 96, 78, 0, 30, 36, 5, mark="y2")
    p.paper(c, 126, 40, 0, 24, 32, lines=4)
    return c


def toolkit():
    """서류 가방과 안내 책자, 지원금 동전, 확인을 마친 서류."""
    c = Canvas()
    p.island(c, 166, 126, r=20)
    p.paper(c, 26, 24, 0, 42, 60, lines=6, seal="y2")
    p.paper(c, 74, 20, 0, 42, 54, lines=5)
    p.shade(c, 34, 52, 78, 24)
    c.box(34, 52, 0, 78, 24, 46, "b")
    c.left(34, 76, 24, 78, 3.4, "b1")
    c.left(67, 76.2, 19, 12, 11, "y2")
    c.line([(60, 64, 46.2), (60, 64, 56), (86, 64, 56), (86, 64, 46.2)], "path navy")
    p.books(c, 124, 40, 0, ("y", "w", "n"), 30, 24, 8)
    p.coin(c, 46, 100, 0, 12, 4)
    p.coin(c, 74, 104, 0, 10, 2)
    p.stack(c, 104, 88, 0, 34, 26, 4, mark="y2")
    return c


def cn():
    """부호가 붙은 상자와 돋보기."""
    c = Canvas()
    p.island(c, 156, 124, r=20)
    p.carton(c, 66, 18, 0, 46, 40, 34)
    p.carton(c, 24, 40, 0, 66, 54, 48)
    p.magnifier(c, 92, 98, 34, 18)
    p.container(c, 120, 62, 0, "b", 30, axis="y")
    return c


def calc():
    """계산기와 인증서, 동전."""
    c = Canvas()
    p.island(c, 156, 124, r=20)
    p.paper(c, 20, 18, 0, 44, 58, lines=6, seal="y2")
    p.calculator(c, 66, 34, 0, 52, 76)
    p.coin(c, 36, 78, 0, 13, 5)
    p.coin(c, 134, 46, 0, 12, 3)
    return c


def ukcalc():
    """세액을 적은 신고서와 계산기, 파운드 동전, 부두에 내린 컨테이너."""
    c = Canvas()
    p.island(c, 178, 138, r=20)
    p.paper(c, 22, 18, 0, 44, 58, lines=6, seal="e2")
    p.calculator(c, 78, 22, 0, 50, 72)
    p.coin(c, 150, 36, 0, 13, 3, sign="pound")
    p.coin(c, 40, 62, 0, 15, 5, sign="pound")
    p.shade(c, 30, 98, 52, 22)
    p.container(c, 28, 96, 0, "b", length=48)
    p.container(c, 28, 107, 0, "w", length=48)
    p.container(c, 34, 101, 9, "y", length=40)
    p.coin(c, 112, 112, 0, 12, 2, sign="pound")
    return c


def countries():
    """나라를 가리키는 표시가 선, 높이가 서로 다른 기둥들."""
    c = Canvas()
    p.island(c, 188, 126, r=20)
    for at, (x, y, high, tone) in enumerate(((20, 22, 58, "w"), (54, 22, 34, "w"), (88, 22, 72, "b"), (122, 22, 46, "w"), (146, 58, 26, "w"))):
        p.shade(c, x + 2, y + 3, 24, 24)
        c.box(x, y, 0, 22, 22, high, tone)
        c.left(x + 4, y + 22, high - 12, 14, 5, "y2" if tone == "b" else "s2")
        p.pin(c, x + 11, y + 11, high, color="y" if tone == "b" else "t", size=.8)
    p.factory(c, 24, 66, 46, 34, 18, n=2)
    p.stack(c, 88, 70, 0, 40, 34, 3, mark="y2")
    return c


def roadmap():
    """계단을 올라 깃발에 닿는 길과, 날짜를 표시한 달력."""
    c = Canvas()
    p.island(c, 176, 132, r=20)
    p.tree(c, 152, 104, .8)
    p.calendar(c, 20, 40, 0, 62, 54, mark=(3, 2), color="n")
    steps = ((16, 48), (43, 33), (70, 18), (97, 4))                  # 뒤의 높은 단부터 그린다
    for y, high in steps:
        c.box(92, y, 0, 50, 27, high, "b" if high == 48 else "w")
    points = [(117, y + 13, high) for y, high in steps]
    for (x, y, z), (_, _, up) in zip(points[1:], points):            # 단마다 앞면을 타고 올라가는 길
        c.line([(x, y, z + .4), (x, y - 13, z + .4), (x, y - 13, up + .4), (x, y - 27, up + .4)], "path")
    for x, y, z in points[1:]:
        c.cyl(x, y, z, 7.5, 3.4, "b")
    x, y, z = points[0]
    c.cyl(x, y, z, 8.5, 3.6, "y")
    p.flag(c, x, y, z + 3.6, 36)
    p.paper(c, 34, 104, 0, 22, 28, lines=3, seal="y2")
    return c


def prepare():
    """할 일을 짚어 가는 목록과 달력."""
    c = Canvas()
    p.island(c, 160, 122, r=20)
    c.box(20, 24, 0, 58, 3.4, 78, "b")
    c.left(24, 27.4, 4, 50, 68, "w1")
    c.box(38, 26, 73, 22, 4, 8, "y")
    for row in range(4):
        z = 56 - row * 15
        c.left(29, 27.6, z, 9, 9, "e2" if row < 3 else "k3")
        if row < 3:
            p.glyph(c, "tickw", lambda u, v, z=z: (33.5 + u * 3.2, 27.7, z + 4.5 + v * 3.2))
        c.left(43, 27.6, z + 5, 26, 2.6, "g3")
        c.left(43, 27.6, z + .6, 18, 2.2, "g2")
    p.calendar(c, 92, 44, 0, 50, 42, mark=(2, 1), color="n")
    points = [(30, 92), (64, 92), (98, 92)]
    c.line([(x, y, .4) for x, y in points], "path")
    for at, (x, y) in enumerate(points):
        c.cyl(x, y, 0, 7, 3.4, "y" if at == 2 else "b")
    p.flag(c, 98, 92, 3.4, 26)
    return c


def terms():
    """펼친 사전과 돋보기."""
    c = Canvas()
    p.island(c, 160, 124, r=20)
    p.openbook(c, 20, 24, 0, 118, 76)
    p.magnifier(c, 104, 68, 36, 19)
    return c


def about():
    """갈림길의 표지판과 지도."""
    c = Canvas()
    p.island(c, 150, 124, r=20)
    c.box(20, 52, 0, 100, 58, 2.4, "w")
    c.flat(24, 56, 2.4, 30, 50, "e1")
    c.flat(56, 56, 2.4, 28, 50, "t1")
    c.flat(86, 56, 2.4, 30, 50, "k3")
    c.line([(30, 96, 2.8), (50, 80, 2.8), (72, 88, 2.8), (102, 68, 2.8)], "path navy")
    p.pin(c, 102, 68, 2.4)
    p.signpost(c, 66, 30, 0, 80)
    p.tree(c, 126, 28, 1)
    p.tree(c, 24, 26, .85)
    return c


def feedback():
    """우체통에 넣는 편지와 말풍선."""
    c = Canvas()
    p.island(c, 158, 122, r=20)
    p.tree(c, 136, 22, .9)
    c.box(88, 32, 36, 54, 4, 38, "w")                               # 말풍선: 판과 꼬리, 그 안의 글줄
    c.poly([(96, 36, 36), (110, 36, 36), (96, 36, 21)], "w2")
    c.left(95, 36.2, 62, 40, 4, "b2")
    c.left(95, 36.2, 53, 40, 2.8, "g2")
    c.left(95, 36.2, 45, 27, 2.8, "g2")
    p.shade(c, 22, 28, 46, 38)
    c.box(22, 28, 0, 46, 38, 48, "b")                               # 우체통: 몸통과 둥근 지붕
    p.vault(c, 22, 28, 48, 46, 38)
    c.left(22, 66.2, 46.4, 46, 2.4, "b1")
    c.left(30, 66.2, 34, 30, 4.6, "n3")
    c.left(30, 66.2, 9, 30, 18, "w1")
    for row in range(3):
        c.left(34, 66.4, 21.6 - row * 4.8, 22 if row != 2 else 13, 2.2, "g2")
    c.poly([(34, 66, 37), (56, 66, 37), (56, 88, 42), (34, 88, 42)], "w1")   # 넣는 중인 편지
    c.poly([(34, 88, 42), (56, 88, 42), (45, 76, 39.4)], "g1")
    p.shade(c, 82, 62, 56, 40)
    c.box(82, 62, 0, 56, 40, 3.4, "w")                              # 앞에 놓인 봉투
    c.poly([(82, 102, 3.5), (82, 62, 3.5), (106, 82, 3.5)], "w2")
    c.poly([(138, 102, 3.5), (138, 62, 3.5), (114, 82, 3.5)], "w3")
    c.poly([(82, 62, 3.6), (138, 62, 3.6), (110, 88, 3.6)], "s1")
    c.line([(82, 62, 3.6), (110, 88, 3.6), (138, 62, 3.6)], "rib")
    c.cyl(110, 85, 3.5, 5.4, 1.8, "y")
    return c


def handbook():
    """펼친 책 위에 선 공장과 배, 관문."""
    c = Canvas()
    p.island(c, 206, 140, r=22)
    top = p.openbook(c, 14, 16, 0, 176, 104, text=False)
    c.poly([(78, 16, top + .1), (128, 16, top + .1), (128, 120, top + .1), (78, 120, top + .1)], "t1")
    for x, y in ((84, 30), (108, 36), (90, 108), (112, 100)):
        c.line([(x, y, top + .3), (x + 12, y, top + .3)], "wave")
    up = Lift(c, top)
    p.chimney(up, 28, 30, 0, 44, 5)
    p.smoke(up, 28, 30, 44, .8)
    p.factory(up, 24, 46, 40, 32, 18, n=2)
    p.ship(up, 74, 52, 62, load=("b", "y", "w"))
    p.columns(up, 146, 34, 32, 28, 18, n=4)
    p.pin(up, 164, 88)
    p.tree(up, 36, 104, .7)
    return c


SCENES = {"news": news, "toolkit": toolkit, "report": report, "rules": rules, "procedure": procedure, "laws": laws, "docs": docs, "cn": cn, "calc": calc, "ukcalc": ukcalc, "countries": countries, "roadmap": roadmap, "prepare": prepare,
          "terms": terms, "about": about, "feedback": feedback, "handbook": handbook}
