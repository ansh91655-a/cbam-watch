"""등각 투영의 캔버스. x축은 오른쪽 아래로, y축은 왼쪽 아래로, z축은 위로 간다.

보이는 면은 셋이다: 윗면(1), 왼쪽 앞면(y가 큰 쪽, 2), 오른쪽 앞면(x가 큰 쪽, 3). 빛은 왼쪽 위에서 온다.
색은 가족의 이름과 밝기를 이은 클래스로 적는다(b1, b2, b3). 뒤에 있는 것부터 차례로 그린다(그린 순서가 곧 겹치는 순서다).
"""
import math

COS, SIN = math.cos(math.radians(30)), 0.5


def _num(value):
    text = f"{value:.1f}"
    return text[:-2] if text.endswith(".0") else text


def _path(points, close=True):
    head = "M" + "L".join(f"{_num(x)} {_num(y)}" for x, y in points)
    return head + ("Z" if close else "")


class Canvas:
    def __init__(self):
        self.out = []
        self.seen = []     # 그려진 점(화면 좌표). 그림의 크기를 정하는 데 쓴다

    # ── 투영과 바탕 ──
    def at(self, x, y, z=0):
        return ((x - y) * COS, (x + y) * SIN - z)

    def _add(self, tag, points):
        self.seen += points
        self.out.append(tag)

    def poly(self, points, cls, extra=""):
        """공간의 점들을 잇는 면."""
        flat = [self.at(*point) for point in points]
        self._add(f'<path class="{cls}" d="{_path(flat)}"{extra}/>', flat)

    def line(self, points, cls, close=False):
        """공간의 점들을 잇는 선(굵기는 클래스가 정한다)."""
        flat = [self.at(*point) for point in points]
        self._add(f'<path class="{cls}" d="{_path(flat, close)}"/>', flat)

    # ── 상자와 면 ──
    def box(self, x, y, z, w, d, h, color, top=None):
        """밑면의 한 귀(x, y, z)에서 시작하는 상자. top을 주면 윗면만 다른 색으로 칠한다."""
        self.poly([(x, y + d, z), (x + w, y + d, z), (x + w, y + d, z + h), (x, y + d, z + h)], f"{color}2")
        self.poly([(x + w, y, z), (x + w, y + d, z), (x + w, y + d, z + h), (x + w, y, z + h)], f"{color}3")
        self.poly([(x, y, z + h), (x + w, y, z + h), (x + w, y + d, z + h), (x, y + d, z + h)], f"{top or color}1")

    def left(self, x, y, z, w, h, cls):
        """왼쪽 앞면(y가 일정한 면) 위의 네모."""
        self.poly([(x, y, z), (x + w, y, z), (x + w, y, z + h), (x, y, z + h)], cls)

    def right(self, x, y, z, d, h, cls):
        """오른쪽 앞면(x가 일정한 면) 위의 네모."""
        self.poly([(x, y, z), (x, y + d, z), (x, y + d, z + h), (x, y, z + h)], cls)

    def flat(self, x, y, z, w, d, cls):
        """바닥과 나란한 네모."""
        self.poly([(x, y, z), (x + w, y, z), (x + w, y + d, z), (x, y + d, z)], cls)

    def slab(self, x, y, z, w, d, h, r, color):
        """귀가 둥근 받침. 앞으로 보이는 옆면은 왼쪽(2)과 오른쪽(3)으로 나눈다."""
        corners = []
        for cx, cy, start in ((x + w - r, y + d - r, 0), (x + r, y + d - r, 90), (x + r, y + r, 180), (x + w - r, y + r, 270)):
            for step in range(0, 91, 10):
                turn = math.radians(start + step)
                corners.append((cx + r * math.cos(turn), cy + r * math.sin(turn)))
        flat = [self.at(cx, cy, 0) for cx, cy in corners]
        right = max(range(len(flat)), key=lambda one: flat[one][0])
        left = min(range(len(flat)), key=lambda one: flat[one][0])
        front = max(range(len(flat)), key=lambda one: flat[one][1])
        for one, two, tone in ((right, front, 3), (front, left, 2)):
            run = []
            at = one
            while True:
                run.append(corners[at])
                if at == two:
                    break
                at = (at + 1) % len(corners)
            self.poly([(a, b, z + h) for a, b in run] + [(a, b, z) for a, b in reversed(run)], f"{color}{tone}")
        self.poly([(a, b, z + h) for a, b in corners], f"{color}1")

    # ── 둥근 것 ──
    def disc(self, x, y, z, r, cls):
        """바닥과 나란한 원."""
        cx, cy = self.at(x, y, z)
        a, b = r * COS * math.sqrt(2), r * SIN * math.sqrt(2)
        self._add(f'<ellipse class="{cls}" cx="{_num(cx)}" cy="{_num(cy)}" rx="{_num(a)}" ry="{_num(b)}"/>', [(cx - a, cy - b), (cx + a, cy + b)])

    def cyl(self, x, y, z, r, h, color, top=None, r2=None, lid=True):
        """선 원기둥(r2를 주면 위가 r2인 원뿔대). 옆면을 세로로 네 띠로 나누어 둥글게 보이게 한다. lid가 거짓이면 윗면을 그리지 않는다(몸통에 두른 띠)."""
        r2 = r if r2 is None else r2
        cx, cy = self.at(x, y, z)
        a, b = r * COS * math.sqrt(2), r * SIN * math.sqrt(2)
        a2, b2 = r2 * COS * math.sqrt(2), r2 * SIN * math.sqrt(2)
        for one, two, tone in ((180, 138, 2), (138, 96, 1), (96, 52, 2), (52, 0, 3)):
            low = [(cx + a * math.cos(math.radians(t)), cy + b * math.sin(math.radians(t))) for t in _steps(one, two)]
            high = [(cx + a2 * math.cos(math.radians(t)), cy - h + b2 * math.sin(math.radians(t))) for t in _steps(two, one)]
            self._add(f'<path class="{color}{tone}" d="{_path(low + high)}"/>', low + high)
        if lid:
            self.disc(x, y, z + h, r2, f"{top or color}1")

    def ball(self, x, y, z, r, color):
        """공. 바탕 원 위에 그늘과 빛을 얹는다."""
        cx, cy = self.at(x, y, z)
        self._add(f'<circle class="{color}2" cx="{_num(cx)}" cy="{_num(cy)}" r="{_num(r)}"/>', [(cx - r, cy - r), (cx + r, cy + r)])
        shade = f"M{_num(cx + r * .5)} {_num(cy - r * .866)}A{_num(r)} {_num(r)} 0 0 1 {_num(cx - r * .5)} {_num(cy + r * .866)}A{_num(r * 1.25)} {_num(r * 1.25)} 0 0 0 {_num(cx + r * .5)} {_num(cy - r * .866)}Z"
        self._add(f'<path class="{color}3" d="{shade}"/>', [])
        self._add(f'<ellipse class="{color}1" cx="{_num(cx - r * .36)}" cy="{_num(cy - r * .38)}" rx="{_num(r * .34)}" ry="{_num(r * .24)}" transform="rotate(-38 {_num(cx - r * .36)} {_num(cy - r * .38)})"/>', [])

    def roll(self, x, y, z, r, length, color, axis="x", face=None, hole=0.0, hole_cls="n3"):
        """누운 원기둥(코일, 가마, 탱크). axis는 길이의 방향이고, (x, y, z)는 뒤쪽 끝의 가운데다. face는 앞에 보이는 동그란 면의 색."""
        def ring(at, radius, turn):
            across, up = radius * math.cos(math.radians(turn)), radius * math.sin(math.radians(turn))
            return (x + at, y + across, z + up) if axis == "x" else (x + across, y + at, z + up)
        turns = list(range(0, 360, 10))
        # 보이는 옆면: 화면에서 앞을 보는 쪽만 칠한다. 축에 따라 밝은 쪽이 다르다
        # x축으로 누운 것은 왼쪽 앞(across가 큰 쪽)과 위가, y축으로 누운 것은 오른쪽 앞과 위가 보인다
        for one, two, tone in ((-35, 15, 3 if axis == "x" else 3), (15, 60, 2), (60, 105, 1), (105, 145, 2)):
            back = [ring(0, r, t) for t in _steps(one, two)]
            fore = [ring(length, r, t) for t in _steps(two, one)]
            self.poly(back + fore, f"{color}{tone}")
        end = [ring(length, r, t) for t in turns]
        self.poly(end, face or f"{color}{3 if axis == 'x' else 2}")
        if hole:
            self.poly([ring(length, r * hole, t) for t in turns], hole_cls)

    # ── 지붕과 관 ──
    def gable(self, x, y, z, w, d, h, color, wall, axis="x"):
        """맞배지붕. axis는 용마루의 방향. wall은 박공(세모 벽)의 색."""
        if axis == "x":
            mid = y + d / 2
            self.poly([(x, y, z), (x + w, y, z), (x + w, mid, z + h), (x, mid, z + h)], f"{color}1")
            self.poly([(x, y + d, z), (x + w, y + d, z), (x + w, mid, z + h), (x, mid, z + h)], f"{color}2")
            self.poly([(x + w, y, z), (x + w, y + d, z), (x + w, mid, z + h)], f"{wall}3")
        else:
            mid = x + w / 2
            self.poly([(x, y, z), (x, y + d, z), (mid, y + d, z + h), (mid, y, z + h)], f"{color}1")
            self.poly([(x + w, y, z), (x + w, y + d, z), (mid, y + d, z + h), (mid, y, z + h)], f"{color}3")
            self.poly([(x, y + d, z), (x + w, y + d, z), (mid, y + d, z + h)], f"{wall}2")

    def saw(self, x, y, z, w, d, h, n, color, wall, glass="s"):
        """톱니지붕: 왼쪽 앞에서 보면 세모가 n개 이어진다."""
        step = w / n
        for at in range(n):
            x0 = x + at * step
            self.poly([(x0, y, z), (x0, y + d, z), (x0, y + d, z + h), (x0, y, z + h)], f"{glass}2")
            self.poly([(x0, y, z + h), (x0 + step, y, z), (x0 + step, y + d, z), (x0, y + d, z + h)], f"{color}1")
            self.poly([(x0, y + d, z), (x0 + step, y + d, z), (x0, y + d, z + h)], f"{wall}2")

    def pipe(self, points, cls):
        """관: 굵은 선 하나와 그 위의 밝은 선."""
        self.line(points, f"{cls} pp")
        self.line(points, "hi pq")

    # ── 화면 좌표에 얹는 것(연기, 화살표) ──
    def raw(self, tag, points=()):
        self._add(tag, list(points))

    def svg(self, pad=6, box=None):
        """(viewBox, 안의 글). box를 주면 그 크기로 자른다."""
        xs = [x for x, _ in self.seen]
        ys = [y for _, y in self.seen]
        left, top = min(xs) - pad, min(ys) - pad
        width, height = max(xs) - left + pad, max(ys) - top + pad
        if box:
            cx, cy = left + width / 2, top + height / 2
            width, height = max(width, box[0]), max(height, box[1])
            left, top = cx - width / 2, cy - height / 2
        return f"{_num(left)} {_num(top)} {_num(width)} {_num(height)}", "".join(self.out)


class Lift:
    """그림을 dz만큼 들어 올려 그리는 캔버스(책이나 판 위에 물건을 놓을 때)."""
    def __init__(self, canvas, dz):
        self.canvas, self.dz = canvas, dz

    def __getattr__(self, name):
        act = getattr(self.canvas, name)
        if name in ("poly", "line"):
            return lambda points, *rest, **more: act([(point[0], point[1], (point[2] if len(point) > 2 else 0) + self.dz) for point in points], *rest, **more)
        if name in ("box", "cyl", "disc", "ball", "roll", "slab", "gable", "saw", "left", "right", "flat", "at"):
            return lambda x, y, z=0, *rest, **more: act(x, y, z + self.dz, *rest, **more)
        if name == "pipe":
            return lambda points, cls: act([(x, y, z + self.dz) for x, y, z in points], cls)
        return act


def _steps(one, two, size=8):
    count = max(2, int(abs(two - one) / size) + 1)
    return [one + (two - one) * at / (count - 1) for at in range(count)]
