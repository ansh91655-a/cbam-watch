// 가격 그림의 두 축에 놓을 눈금을 정한다. 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_chartaxis.py).
const DAY = 86400000;
const MONTH = 30.44 * DAY;
const STEPS = [1, 3, 6, 12, 24, 60];     // 눈금 사이의 달 수
const APART = { row: 88, stack: 46 };   // 이웃한 이름이 겹치지 않는 가장 좁은 간격(화면 점). 해를 달의 아래 줄에 적으면(stack) 더 좁아도 된다

function niceStep(span, count) {
  const raw = span / count;
  const magnitude = 10 ** Math.floor(Math.log10(raw));
  const unit = raw / magnitude;
  return (unit <= 1 ? 1 : unit <= 2 ? 2 : unit <= 5 ? 5 : 10) * magnitude;
}

export function valueAxis(values) {
  const low = Math.min(...values);
  const high = Math.max(...values);
  const pad = Math.max((high - low) * 0.3, high * 0.04);
  const step = niceStep(high - low + pad * 2, 4);
  const min = Math.floor((low - pad) / step) * step;
  const max = Math.ceil((high + pad) / step) * step;
  const ticks = [];
  for (let value = min; value <= max + step / 1000; value += step) ticks.push(Math.round(value * 100) / 100);
  return { min, max, ticks };
}

// 세로축이 0에서 시작하지 않을 때 그림 아래에 적는 말. 높이의 차이가 값의 차이보다 커 보이기 때문이다. 0에서 시작하면 빈 글.
export function cutNote(axis, unit) {
  return axis.min > 0 ? `세로축은 ${axis.min}${unit}부터 표시합니다.` : "";
}

// 달의 첫날에 눈금을 둔다: [{ at, month: "4월", year: "2027년" 또는 "" }]. 해는 처음 눈금과 1월에만 적는다.
// 기간이 길어지거나 그림의 너비(wide)가 좁아 이름이 겹치면 석 달, 여섯 달, 한 해, 두 해 간격으로 넓힌다.
export function timeTicks(from, to, wide, stacked = false) {
  const months = (to - from) / MONTH;
  const least = months <= 8 ? 1 : months <= 30 ? 3 : months <= 72 ? 6 : 12;
  const every = STEPS.find((step) => step >= least && (step * wide) / months >= APART[stacked ? "stack" : "row"]) || STEPS[STEPS.length - 1];
  const ticks = [];
  const cursor = new Date(from);
  let year = cursor.getUTCFullYear();
  let month = cursor.getUTCMonth();
  for (let guard = 0; guard < 600; guard += 1) {
    const at = Date.UTC(year, month, 1);
    if (at > to) break;
    if (at >= from && (year * 12 + month) % every === 0) ticks.push({ at, month: `${month + 1}월`, year: ticks.length === 0 || month === 0 ? `${year}년` : "" });
    month += 1;
    if (month > 11) { month = 0; year += 1; }
  }
  return ticks;
}
