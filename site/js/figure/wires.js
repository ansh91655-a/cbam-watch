// 관계도의 선: 칸과 칸을 잇는 꺾은선의 점을 셈한다. 화면을 모르는 순수한 셈이라 시험이 그대로 부른다(tests/test_figure_geometry.py).
// 칸은 {x, y, w, h}이고 좌표는 그림 안의 것이다. 나가는 쪽과 들어가는 쪽은 l(왼쪽), r(오른쪽), t(위), b(아래)로 적는다.
const LANE = 18;      // 같은 두 칸 사이에 나란히 놓는 선의 간격
const DETOUR = 18;    // 같은 쪽으로 나갔다가 들어올 때 칸에서 떨어지는 거리
const NEAR = 10;      // 이만큼은 겹쳐야 곧은 선으로 잇는다

const FACING = { r: "l", l: "r", t: "b", b: "t" };
const flat = (side) => side === "l" || side === "r";

// 적지 않은 쪽을 두 칸의 자리로 정한다: 옆으로 떨어져 있으면 옆으로, 위아래로만 떨어져 있으면 위아래로 잇는다
export function sides(from, to, out, into) {
  if (out && into) return [out, into];
  const beside = to.x >= from.x + from.w || to.x + to.w <= from.x;
  const way = beside ? (to.x > from.x ? "r" : "l") : (to.y > from.y ? "b" : "t");
  const first = out || (into ? FACING[into] : way);
  return [first, into || FACING[first]];
}

// 변 위의 한 점. at은 변의 어디쯤인지(0에서 1), shift는 거기에서 더 밀 거리
function edge(box, side, shift, at = 0.5) {
  const [x, y] = [box.x + box.w * at + shift, box.y + box.h * at + shift];
  if (side === "r") return [box.x + box.w, y];
  if (side === "l") return [box.x, y];
  if (side === "t") return [x, box.y];
  return [x, box.y + box.h];
}

// 마주 보는 두 변이 겹치는 자리의 가운데. 겹치지 않으면 null
function shared(from, to, across) {
  const [at, size] = across ? ["y", "h"] : ["x", "w"];
  const low = Math.max(from[at], to[at]);
  const high = Math.min(from[at] + from[size], to[at] + to[size]);
  return high - low >= NEAR ? (low + high) / 2 : null;
}

// 선이 지나는 점들
export function route(from, to, { out, into, outAt, intoAt, lane = 0, turn = 0.5 } = {}) {
  const [first, last] = sides(from, to, out, into);
  const shift = lane * LANE;
  if (FACING[first] === last) {
    const across = flat(first);
    const line = outAt === undefined && intoAt === undefined ? shared(from, to, across) : null;
    if (line !== null) {
      const start = edge(from, first, 0);
      const end = edge(to, last, 0);
      return across ? [[start[0], line + shift], [end[0], line + shift]] : [[line + shift, start[1]], [line + shift, end[1]]];
    }
    const start = edge(from, first, shift, outAt);
    const end = edge(to, last, shift, intoAt);
    if (across) {
      const x = start[0] + (end[0] - start[0]) * turn;
      return [start, [x, start[1]], [x, end[1]], end];
    }
    const y = start[1] + (end[1] - start[1]) * turn;
    return [start, [start[0], y], [end[0], y], end];
  }
  const start = edge(from, first, shift, outAt);
  const end = edge(to, last, first === last ? shift : 0, intoAt);
  if (first === last) {  // 같은 쪽으로 나갔다가 들어온다: 두 칸의 바깥을 돌아간다
    if (flat(first)) {
      const x = first === "r" ? Math.max(start[0], end[0]) + DETOUR : Math.min(start[0], end[0]) - DETOUR;
      return [start, [x, start[1]], [x, end[1]], end];
    }
    const y = first === "b" ? Math.max(start[1], end[1]) + DETOUR : Math.min(start[1], end[1]) - DETOUR;
    return [start, [start[0], y], [end[0], y], end];
  }
  return [start, flat(first) ? [end[0], start[1]] : [start[0], end[1]], end];
}

const round = (value) => Math.round(value * 10) / 10;

// 모서리를 둥글린 길
export function path(points, radius = 9) {
  const parts = [`M${round(points[0][0])} ${round(points[0][1])}`];
  for (let at = 1; at < points.length - 1; at += 1) {
    const [before, here, after] = [points[at - 1], points[at], points[at + 1]];
    const inLength = Math.hypot(here[0] - before[0], here[1] - before[1]);
    const outLength = Math.hypot(after[0] - here[0], after[1] - here[1]);
    const cut = Math.min(radius, inLength / 2, outLength / 2);
    if (!cut) continue;
    const one = [here[0] - ((here[0] - before[0]) / inLength) * cut, here[1] - ((here[1] - before[1]) / inLength) * cut];
    const two = [here[0] + ((after[0] - here[0]) / outLength) * cut, here[1] + ((after[1] - here[1]) / outLength) * cut];
    parts.push(`L${round(one[0])} ${round(one[1])}`, `Q${round(here[0])} ${round(here[1])} ${round(two[0])} ${round(two[1])}`);
  }
  const end = points[points.length - 1];
  parts.push(`L${round(end[0])} ${round(end[1])}`);
  return parts.join("");
}

// 선 위의 번호나 말을 놓을 자리: 가장 긴 토막의 가운데
export function badge(points) {
  let best = 0;
  let spot = points[0];
  for (let at = 1; at < points.length; at += 1) {
    const [one, two] = [points[at - 1], points[at]];
    const length = Math.hypot(two[0] - one[0], two[1] - one[1]);
    if (length > best) {
      best = length;
      spot = [(one[0] + two[0]) / 2, (one[1] + two[1]) / 2];
    }
  }
  return [round(spot[0]), round(spot[1])];
}

// 화살촉: 마지막 토막의 방향으로 놓는 세모
export function head(points, size = 6) {
  const end = points[points.length - 1];
  const before = points[points.length - 2];
  const length = Math.hypot(end[0] - before[0], end[1] - before[1]) || 1;
  const [dx, dy] = [(end[0] - before[0]) / length, (end[1] - before[1]) / length];
  const back = [end[0] - dx * size * 1.5, end[1] - dy * size * 1.5];
  return `M${round(end[0])} ${round(end[1])}L${round(back[0] - dy * size * 0.8)} ${round(back[1] + dx * size * 0.8)}L${round(back[0] + dy * size * 0.8)} ${round(back[1] - dx * size * 0.8)}Z`;
}
