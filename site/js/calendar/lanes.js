// 일정선의 이름표를 놓는 셈. 이름표는 날짜 자리의 기둥에 붙어 선 위에 여러 단으로 쌓인다(0이 선에 가장 가까운 단).
// 지키는 것: 같은 단의 이름표끼리 겹치지 않고, 어느 기둥도 다른 이름표의 글을 가로지르지 않으며, 이름표가 그림 밖으로 나가지 않는다.
// 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_lanes.py).

const CLEAR = 4;     // 기둥과 남의 이름표 사이에 두는 틈
const STEPS = 1500;  // 한 번에 해 보는 자리의 수(일정이 몰린 해에 화면이 멈칫하지 않게)

const inside = (x, box) => x > box.left - CLEAR && x < box.right + CLEAR;

// 새로 놓을 자리(spot)가 이미 놓은 것(other)과 부딪히는지
function clash(spot, other, gap) {
  if (spot.lane === other.lane) return spot.left < other.right + gap && other.left < spot.right + gap;
  return spot.lane < other.lane ? inside(other.center, spot) : inside(spot.center, other);
}

// 늦은 것부터 하나씩 놓아 본다. 막히면 앞에 놓은 것의 자리를 바꿔 다시 해 본다(steps가 다할 때까지).
function place(items, at, placed, { width, label, gap }, lanes, budget) {
  if (at === items.length) return placed;
  for (let lane = 0; lane < lanes; lane += 1) {
    for (const flipped of [false, true]) {   // 기둥의 오른쪽에 붙이는 것을 먼저 본다
      if (budget.steps <= 0) return null;
      budget.steps -= 1;
      const center = items[at].center;
      const left = flipped ? center - label : center;
      const spot = { ...items[at], lane, flipped, left, right: left + label };
      if (left < 0 || spot.right > width || placed.some((other) => clash(spot, other, gap))) continue;
      const done = place(items, at + 1, [...placed, spot], { width, label, gap }, lanes, budget);
      if (done) return done;
    }
  }
  return null;
}

// items: [{ center, ... }](center는 선 위의 자리, 픽셀). 하나라도 놓을 자리가 없으면 null.
// 적은 단으로 놓을 수 있으면 그렇게 놓는다(그림이 낮을수록 읽기 쉽다).
export function arrange(items, options) {
  const sorted = [...items].sort((a, b) => b.center - a.center);
  for (let lanes = 1; lanes <= options.lanes; lanes += 1) {
    const done = place(sorted, 0, [], options, lanes, { steps: STEPS });
    if (done) return done;
  }
  return null;
}

// 먼저 줄 차례(items의 차례)대로 하나씩 더해 보며, 놓을 수 있는 것만 most개까지 놓는다.
export function fitLabels(items, options, most = Infinity) {
  let chosen = [];
  let fit = [];
  for (const item of items) {
    if (chosen.length >= most) break;
    const next = arrange([...chosen, item], options);
    if (!next) continue;
    chosen = [...chosen, item];
    fit = next;
  }
  return fit;
}
