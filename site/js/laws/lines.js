// 조각의 문단들을 화면의 줄로 묶는다. 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_lawlines.py).
// 문단의 꼴(shapes), 단계(indents), 번호(leads), 상자(boxes)는 자료에 적혀 있다(tools/laws/look.py). 없는 문서는 모두 문단이다.
//
// 줄의 종류(type)
//   row      문단 하나: at(몇 번째 문단인지), shape, depth(글이 시작하는 단계), lead(글 앞에 적힌 번호),
//            terms(앞줄에 따로 적힌 번호나 변수의 이름. 문단의 차례들), tails(뒤에 붙는 문장 부호. 문단의 차례들)
//   equation 수식 한 줄: at, tails
//   table    표 하나: from부터 to까지의 문단이 칸이다. alone이면 칸이 하나뿐인 표(강조한 상자)다
//   labels   그림 안의 글자: from부터 to까지
// 줄마다 box(개정문의 새 글 상자에 들었으면 { depth, first, last }, 아니면 null)와 top(가장 바깥 항목의 시작이라 위에 금을 긋는지)이 붙는다.

const CELL = /^t[hd]:/;
const HEADING = /^h(\d)$/;
const NUMBER = /^‘?(\d+[a-z]*\.|\(\d+[a-z]*\))$/;      // 항, 정의, 개정 지시, 전문의 번호. 호의 (a)나 줄표에는 금을 긋지 않는다
const tableOf = (shape) => shape.split(":")[1];
const isCell = (shape) => CELL.test(shape || "");

// 제목 줄의 단. 제목이 아니면 0
export function headingLevel(shape) {
  const hit = HEADING.exec(shape || "");
  return hit ? Number(hit[1]) : 0;
}

function boxOf(boxes, at) {
  const hit = boxes.find(([from, to]) => from <= at && at <= to);
  return hit ? { from: hit[0], to: hit[1], depth: hit[2] } : null;
}

export function lines(part) {
  const shapes = part.shapes || [];
  const boxes = part.boxes || [];
  const value = (name, at, none) => (part[name] ? part[name][at] : none);
  const size = part.blocks.length;
  const row = (at, shape, terms = []) => ({ type: "row", at, shape, depth: value("indents", at, 0) || 0, lead: value("leads", at, "") || "", terms, tails: [] });
  const made = [];
  let waiting = [];   // 다음 문단의 앞에 붙을 번호
  const settle = () => { made.push(...waiting.map((at) => row(at, "p"))); waiting = []; };
  for (let at = 0; at < size;) {
    const shape = shapes[at] || "p";
    const last = made[made.length - 1];
    let end = at + 1;
    if (isCell(shape)) {
      while (end < size && isCell(shapes[end]) && tableOf(shapes[end]) === tableOf(shape)) end += 1;
      settle();
      const spots = new Set(shapes.slice(at, end).map((one) => one.split(":").slice(2, 4).join(":")));
      made.push({ type: "table", from: at, to: end - 1, alone: spots.size === 1 });
    } else if (shape === "figure") {
      while (end < size && shapes[end] === "figure") end += 1;
      settle();
      made.push({ type: "labels", from: at, to: end - 1 });
    } else if (shape === "lead" && !["front", "cover"].includes(part.kind)) {
      waiting.push(at);
    } else if (shape === "tail" && last && last.tails && !waiting.length) {
      last.tails.push(at);
    } else if (shape === "formula") {
      settle();
      made.push({ type: "equation", at, tails: [] });
    } else {
      made.push(row(at, shape === "lead" || shape === "tail" ? "p" : shape, waiting));
      waiting = [];
    }
    at = end;
  }
  settle();
  return framed(made, boxes);
}

// 줄마다 상자와 금을 정한다
function framed(made, boxes) {
  const start = (line) => (line.type === "row" && line.terms.length ? line.terms[0] : line.from ?? line.at);
  const placed = made.map((line) => ({ ...line, box: boxOf(boxes, start(line)) }));
  const outer = Math.min(...placed.filter((line) => line.type === "row" && NUMBER.test(line.lead) && !line.box && line.shape === "li").map((line) => line.depth));
  return placed.map((line, index) => {
    const same = (other) => Boolean(other && other.box && line.box && other.box.from === line.box.from);
    const box = line.box ? { depth: line.box.depth, first: !same(placed[index - 1]), last: !same(placed[index + 1]) } : null;
    return { ...line, box, top: index > 0 && !box && line.type === "row" && NUMBER.test(line.lead) && line.shape === "li" && line.depth === outer };
  });
}

// 목차에 보일 이 조각 안의 항목들: [{ at, text, level }]. 개정 조문은 고치는 조마다, 부속서는 작은 제목마다 하나씩이다.
const SUB_MAX = 48;          // 이보다 많으면 가장 큰 제목만 보인다
const GLOSS = /\([A-Za-z][^()가-힣]*\)/g;
export function sections(part) {
  if (part.entries && part.entries.length) return part.entries.map((entry) => ({ at: entry.at, text: `${entry.no} ${entry.name}`, level: 1 }));
  if (part.kind !== "annex" || !part.shapes) return [];
  const heads = part.shapes.map((shape, at) => ({ at, level: headingLevel(shape) })).filter((one) => one.level)
    .map((one) => ({ ...one, text: (part.blocks[one.at][1] || part.blocks[one.at][0]).replace(GLOSS, "").replace(/^‘/, "").trim() }));
  const levels = [...new Set(heads.map((one) => one.level))].sort((a, b) => a - b);
  for (const keep of [levels.slice(0, 2), levels.slice(0, 1)]) {
    const found = heads.filter((one) => keep.includes(one.level)).map((one) => ({ ...one, level: keep.indexOf(one.level) + 1 }));
    if (found.length > 1 && found.length <= SUB_MAX) return found;
  }
  return [];
}
