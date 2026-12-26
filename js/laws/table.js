// 규정 원문의 표 하나를 그린다. 칸은 "th:표:줄:칸"이나 "td:표:줄:칸"이고, 칸 안에 든 목록 항목 같은 것은 뒤에 ":li1"처럼, 합쳐진 칸은 그 뒤에 ":s칸수x줄수"로 붙는다.
// 칸마다 원문과 국문을 위아래로 둔다. 수와 기호처럼 두 말이 같은 칸은 한 번만 적는다.
import { focusWhenScrollable, h } from "../ui/dom.js";

const NUMERIC = /^[\s\d.,%×x–—\-+±<>≤≥/()]+$/;      // 수만 든 칸(CN 코드, 계수, 퍼센트): 줄이 갈라지지 않게 한다

// 칸의 자리와 합쳐진 정보: "td:3:2:1:li1:s2x1" → { head, line, column, inner, cols, rows }
function spot(shape) {
  const [kind, , line, column, inner = "", span = ""] = shape.split(":");
  const [cols, rows] = span ? span.slice(1).split("x").map(Number) : [1, 1];
  return { head: kind === "th", line: Number(line), column: Number(column), inner, cols, rows, spanned: Boolean(span) };
}

// 표의 문단들을 칸으로 모은다. draw(at, inner, terms)는 칸 안의 문단 하나를 그리는 함수다(terms는 앞에 따로 적힌 번호의 문단들)
function gather(from, to, shapes, blocks, draw) {
  const cells = new Map();  // "줄:칸" → { head, items, cols, rows, numeric }
  const lines = [];
  let width = 0, spanned = false, terms = [];
  for (let at = from; at <= to; at += 1) {
    const place = spot(shapes[at]);
    const key = `${place.line}:${place.column}`;
    if (!cells.has(key)) {
      cells.set(key, { head: place.head, items: [], cols: place.cols, rows: place.rows, numeric: true });
      spanned = spanned || place.spanned;
      width = Math.max(width, place.column + place.cols - 1);
      if (!lines.includes(place.line)) lines.push(place.line);
      terms = [];
    }
    const cell = cells.get(key);
    cell.numeric = cell.numeric && NUMERIC.test(blocks[at][0]);
    const follows = at < to && spot(shapes[at + 1]).line === place.line && spot(shapes[at + 1]).column === place.column;
    if (place.inner === "lead" && follows) { terms.push(at); continue; }
    cell.items.push(draw(at, place.inner === "lead" ? "" : place.inner, terms));
    terms = [];
  }
  return { cells, lines, width, spanned };
}

export function table(part, line, draw) {
  const { cells, lines, width, spanned } = gather(line.from, line.to, part.shapes, part.blocks, draw);
  const covered = new Set();  // 위나 왼쪽의 합쳐진 칸이 차지한 자리
  const body = lines.map((number) => {
    const made = [];
    let last = 0;
    for (let column = 1; column <= width; column += 1) if (cells.has(`${number}:${column}`)) last = column;
    for (let column = 1; column <= width; column += 1) {
      const key = `${number}:${column}`;
      if (covered.has(key)) continue;
      const cell = cells.get(key);
      if (!cell) {
        if (spanned || column < last) made.push(h("td", {}));
        continue;
      }
      // 합쳐진 칸의 정보가 없는 표에서 칸이 모자란 줄은 마지막 칸을 표의 끝까지 늘린다
      const cols = !spanned && column === last && last < width ? width - last + 1 : cell.cols;
      for (let down = 0; down < cell.rows; down += 1) for (let across = 0; across < cols; across += 1) covered.add(`${number + down}:${column + across}`);
      const deep = lines.filter((one) => one >= number && one < number + cell.rows).length;   // 제 칸이 하나도 없는 줄은 그리지 않으므로 세지 않는다
      made.push(h(cell.head ? "th" : "td", { colspan: cols > 1 ? String(cols) : null, rowspan: deep > 1 ? String(deep) : null, "data-num": cell.numeric ? "" : null }, cell.items));
    }
    return h("tr", {}, made);
  });
  const wrap = h("div", { class: "law-table", role: "group", "aria-label": "원문의 표" }, h("table", {}, h("tbody", {}, body)));
  focusWhenScrollable(wrap);
  return wrap;
}
