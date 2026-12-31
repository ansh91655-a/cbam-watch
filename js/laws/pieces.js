// 문단의 글 한 줄을 꼴이 같은 조각으로 자른다: 첨자, 기울임, 각주 번호, 병기한 영문, 찾은 낱말, 글 안에 든 기호 그림.
// 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_lawlines.py). 그리는 일은 text.js가 한다.
import { keepWhole } from "../ui/format.js";
import { addresses } from "./address.js";
import { split } from "./engine.js";

// 국문 뒤에 붙인 영문: "내재배출량(embedded emissions)". 호의 번호 "(iii)", 약자 "(AGC)", 단위 "(kg N)"은 뺀다(네 글자가 넘는 영어 낱말이 있어야 한다)
const GLOSS = /(?<=[가-힣’”])\((?=[^()]*[A-Za-z]{4})(?!x*(?:ix|iv|v?i{0,3})\))(?!https?:)[A-Za-z][^()가-힣]{2,80}\)/g;

// 자리는 모두 원래 글(text)에서 센 것이다. from은 앞에서 떼어 낼 글자 수(번호는 따로 그린다)다.
// 돌려주는 것: [{ text, names, href(주소일 때) }]와 [{ picture: [파일, 너비, 높이] }]가 차례대로 섞인 목록
export function pieces(text, { styles = [], pictures = [], needles = [], from = 0, glossed = false } = {}) {
  const ranges = [];
  const cuts = new Set([from, text.length]);
  const mark = (start, end, name) => {
    const [first, last] = [Math.max(start, from), Math.min(end, text.length)];
    if (first >= last) return;
    ranges.push([first, last, name]);
    cuts.add(first).add(last);
  };
  styles.forEach(([start, end, name]) => mark(start, end, name));
  if (glossed) {
    for (const hit of text.matchAll(GLOSS)) {
      const end = hit.index + hit[0].length;
      if (!styles.some(([first, last]) => first < end && hit.index < last)) mark(hit.index, end, "gloss");    // 첨자가 든 괄호는 변수의 이름이다
    }
  }
  const links = addresses(text);
  links.forEach(([start, end]) => mark(start, end, "link"));
  if (needles.length) {
    let at = 0;
    for (const [piece, on] of split(text, needles)) {
      if (on) mark(at, at + piece.length, "hit");
      at += piece.length;
    }
  }
  const spots = pictures.map(([at, ...picture]) => [Math.min(Math.max(at, from), text.length), picture]);
  spots.forEach(([at]) => cuts.add(at));
  const shown = keepWhole(text);      // 글자 수는 그대로다(띄어쓰기를 줄이 갈라지지 않는 것으로 바꾼다)
  const order = [...cuts].sort((a, b) => a - b);
  const made = [];
  order.forEach((start, index) => {
    made.push(...spots.filter(([at]) => at === start).map(([, picture]) => ({ picture })));
    const end = order[index + 1];
    if (end === undefined) return;
    const piece = { text: shown.slice(start, end), names: [...new Set(ranges.filter(([first, last]) => first <= start && end <= last).map(([, , name]) => name))] };
    const link = links.find(([first, last]) => first <= start && end <= last);
    made.push(link ? { ...piece, href: link[2] } : piece);
  });
  return made;
}
