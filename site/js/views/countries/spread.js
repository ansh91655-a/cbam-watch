// 이 품목의 값이 있는 모든 나라의 분포. 점 하나가 나라 하나이고, 겹치는 점은 위아래로 쌓는다(js/countries/swarm.js).
import { HOME, METRICS } from "../../countries/compare.js";
import { lay, ticks } from "../../countries/swarm.js";
import { h } from "../../ui/dom.js";
import { s } from "../../ui/svg.js";
import { homeOf, METRIC_NAME, shown, UNIT } from "./words.js";

const kindOf = (state, code) => (code === HOME ? "home" : state.picked.includes(code) ? "picked" : "rest");
const ORDER = { rest: 0, picked: 1, home: 2 };   // 뒤에 그린 점이 위에 놓인다

export function spreadPanel(ctx) {
  const { state, found, book } = ctx;
  const { metric } = state;
  const pick = METRICS[metric];
  const own = found.countries.filter((row) => row.own);
  if (own.length < 3) return null;
  const home = homeOf(found);
  const holder = h("div", { class: "chart ct-swarm" });
  const read = h("p", { class: "ct-read", "aria-hidden": "true" });
  const say = (row) => { read.textContent = row ? `${row.ko} ${shown(row, metric)} ${UNIT[metric]}` : "점을 누르거나 가리키면 국가와 값이 표시됩니다."; };
  let drawn = 0;

  function draw() {
    const width = Math.round(Math.min(Math.max(holder.clientWidth, 260), 1100));
    if (width === drawn) return;
    drawn = width;
    const r = width < 480 ? 4.5 : 6;
    const box = { left: 14, right: 18, top: 34, bottom: 30 };
    const steps = ticks(Math.max(...own.map(pick), pick(found.other)));
    const most = steps[steps.length - 1];
    const x = (value) => box.left + (value / most) * (width - box.left - box.right);
    const { levels, top } = lay(own.map((row) => x(pick(row))), r * 2 + 1.5);
    const step = r * 2 + 1.5;
    const middle = box.top + top * step + r + 4;
    const floor = middle + top * step + r + 8;
    const height = floor + box.bottom;
    const line = x(pick(found.other));
    const right = line > width * 0.62;
    const dots = own.map((row, index) => ({ row, level: levels[index], kind: kindOf(state, row.code) })).sort((a, b) => ORDER[a.kind] - ORDER[b.kind]);
    const svg = s("svg", { width, height, viewBox: `0 0 ${width} ${height}`, role: "img",
      "aria-label": `${METRIC_NAME[metric]}의 분포. 값이 있는 ${own.length}개국, 대한민국 ${shown(home, metric)}, ${book.other.ko} ${shown(found.other, metric)}` }, [
      s("g", { class: "axis" }, [
        ...steps.map((value) => s("line", { class: "grid", x1: x(value), x2: x(value), y1: box.top - 6, y2: floor })),
        s("line", { class: "base", x1: box.left, x2: width - box.right, y1: floor, y2: floor }),
        ...steps.map((value) => s("text", { x: x(value), y: floor + 18, "text-anchor": "middle", text: value.toLocaleString("ko-KR", { maximumFractionDigits: 2 }) })),
      ]),
      s("line", { class: "ct-other-line", x1: line, x2: line, y1: box.top - 10, y2: floor }),
      s("text", { class: "ct-other-name", x: right ? line - 7 : line + 7, y: box.top - 14, "text-anchor": right ? "end" : "start", text: `${book.other.ko} ${shown(found.other, metric)}` }),
      ...dots.map(({ row, level, kind }) => s("circle", { class: `ct-dot ct-dot-${kind}`, "data-code": row.code, cx: x(pick(row)).toFixed(1), cy: (middle + level * step).toFixed(1), r: kind === "home" ? r + 1.5 : r })),
    ]);
    holder.replaceChildren(svg);
  }

  const over = (event) => {
    const dot = event.target.closest && event.target.closest("[data-code]");
    if (dot) say(own.find((row) => row.code === dot.getAttribute("data-code")));
  };
  holder.addEventListener("pointerover", over);
  holder.addEventListener("click", over);
  say(null);
  new ResizeObserver(draw).observe(holder);
  return h("section", { class: "panel ct-panel", "aria-labelledby": "h-ct-spread" }, [
    h("h2", { id: "h-ct-spread", text: "전체 국가의 분포" }),
    h("p", { class: "sub calc-sub", text: `이 품목의 값이 법령의 표에 있는 ${own.length}개국의 ${METRIC_NAME[metric]}(${UNIT[metric]})입니다. 점 하나가 국가 하나입니다.` }),
    h("ul", { class: "ct-legend" }, [["home", "대한민국"], ["picked", "선택한 국가"], ["rest", "그 밖의 국가"]].map(([kind, text]) => h("li", {}, [h("span", { class: `ct-point ct-point-${kind}`, "aria-hidden": "true" }), h("span", { text })]))),
    holder,
    read,
  ]);
}
