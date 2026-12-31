// 코드 아래의 여러 품목을 어떤 차례로 묶어 보일지의 셈. 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_goodslist.py).
import { nearest, wordsOf } from "./words.js";

const SUBHEADING = 6;   // 묶는 자릿수: HS 코드의 여섯 자리(소호)

// lines: 품목마다의 값(js/cn/sheet.js의 line), word: 품목명으로 찾아왔을 때의 그 말.
// 돌려주는 것: [{ word, code, lines }]. 이름이 맞는 품목을 맨 앞 한 묶음으로 두고(word), 나머지를 여섯 자리 코드마다 묶는다(code).
// 이름이 맞는 품목이 없거나 모두 맞으면 따로 떼지 않는다.
export function blocks(lines, word = "") {
  const words = wordsOf(word);
  const near = words.length ? nearest(lines, words, (one) => ({ name: `${one.ko || ""}|${one.text}`, trade: [] })) : [];   // 업계에서 부르는 말(also)은 네 자리 코드가 함께 쓰는 것이라 그 아래의 품목을 가리지 못한다
  const first = near.length < lines.length ? near : [];
  const groups = new Map();
  for (const one of lines) {
    if (first.includes(one)) continue;
    const code = one.code.slice(0, SUBHEADING);
    if (!groups.has(code)) groups.set(code, []);
    groups.get(code).push(one);
  }
  return [...(first.length ? [{ word, code: "", lines: first }] : []), ...[...groups].map(([code, own]) => ({ word: "", code, lines: own }))];
}

// 처음에 보일 만큼만 남긴 묶음들과 접어 둔 수: { now: [{ …묶음, count(묶음의 모든 품목 수), lines(보일 품목) }], rest }
// 접은 것이 한두 줄뿐이면 단추를 두지 않고 모두 보인다
export function folded(groups, limit, slack = 2) {
  const total = groups.reduce((sum, one) => sum + one.lines.length, 0);
  let left = total <= limit + slack ? total : limit;
  const now = [];
  for (const group of groups) {
    if (left <= 0) break;
    now.push({ ...group, count: group.lines.length, lines: group.lines.slice(0, left) });
    left -= group.lines.length;
  }
  return { now, rest: total - now.reduce((sum, one) => sum + one.lines.length, 0) };
}
