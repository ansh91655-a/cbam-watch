// 분포 그림의 셈: 값이 비슷한 점들이 겹치지 않게 위아래로 쌓는다. 화면 요소를 다루지 않는다(tests/test_countries.py가 node로 돌린다).

// xs: 점마다의 가로 자리(왼쪽부터), size: 점의 지름과 사이. 돌려주는 것: 점마다의 층(0, 1, -1, 2, -2 …)과 가장 높은 층
export function lay(xs, size) {
  const order = xs.map((x, index) => ({ x, index })).sort((a, b) => a.x - b.x || a.index - b.index);
  const ends = new Map();     // 층마다 마지막 점의 가로 자리
  const levels = new Array(xs.length).fill(0);
  let top = 0;
  for (const { x, index } of order) {
    let step = 0;
    let level = 0;
    while (ends.has(level) && x - ends.get(level) < size) {
      step += 1;
      level = step % 2 ? (step + 1) / 2 : -step / 2;
    }
    ends.set(level, x);
    levels[index] = level;
    top = Math.max(top, Math.abs(level));
  }
  return { levels, top };
}

// 축의 눈금: 0부터 top을 덮는 데까지 보기 좋은 간격으로(다섯 안팎)
export function ticks(top, wanted = 5) {
  if (!(top > 0)) return [0, 1];
  const rough = top / wanted;
  const power = 10 ** Math.floor(Math.log10(rough));
  const step = [1, 2, 2.5, 5, 10].map((one) => one * power).find((one) => one >= rough - 1e-12);
  const found = [];
  for (let value = 0; value < top + step - 1e-9; value += step) found.push(Number(value.toFixed(6)));
  return found;
}
