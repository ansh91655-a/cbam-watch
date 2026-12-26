// 가격 그림. 가격은 적용 기간 동안 같은 값이므로 계단 모양의 선으로 그린다.
// 값은 그림을 가리키지 않아도 아래 표에서 모두 볼 수 있다(그림 위의 풍선은 보조 수단이다).
// 세로축이 0에서 시작하지 않으면 그림 아래에 그렇게 적고, 선 아래의 칠은 바닥으로 갈수록 옅어지게 한다(칠의 높이를 값으로 읽지 않게).
// 선에는 길이를 1로 적어 둔다(pathLength). 화면에 들어올 때 선이 왼쪽에서 그려지게 하는 데 쓴다(motion.css).
import { cutNote, timeTicks, valueAxis } from "./chartaxis.js";
import { fill, h } from "./dom.js";
import { price } from "./format.js";
import { s } from "./svg.js";

const DAY = 86400000;
const FADE = "chart-fade";
const NARROW = 520;   // 이보다 좁으면 그림을 낮추고, 눈금의 해를 달의 아래 줄에 적는다
const time = (iso) => Date.parse(`${iso}T00:00:00Z`);

// 계단의 한 칸: 기간의 시작부터 끝 다음 날까지.
function steps(rows) {
  return rows.map((row) => ({ row, start: time(row.from), end: time(row.to) + DAY, value: Number(row.value) }));
}

// 값을 적어 둘 칸을 고른다. 칸이 몇 개 안 되면 모두, 많으면 마지막과 가장 높은 값과 가장 낮은 값만.
function labelled(list) {
  if (list.length <= 4) return new Set(list.map((_, index) => index));
  const values = list.map((step) => step.value);
  return new Set([list.length - 1, values.indexOf(Math.max(...values)), values.indexOf(Math.min(...values))]);
}

function linePath(list, x, y) {
  let path = "";
  list.forEach((step, index) => {
    const joined = index > 0 && step.start - list[index - 1].end <= DAY;
    path += `${joined ? "V" + y(step.value) : "M" + x(step.start) + " " + y(step.value)}H${x(step.end)}`;
  });
  return path;
}

function areaPath(list, x, y, floor) {
  let path = "";
  let open = null;
  list.forEach((step, index) => {
    const joined = index > 0 && step.start - list[index - 1].end <= DAY;
    if (!joined) {
      if (open !== null) path += `V${floor}H${open}Z`;
      open = x(step.start);
      path += `M${open} ${floor}V${y(step.value)}`;
    } else {
      path += `V${y(step.value)}`;
    }
    path += `H${x(step.end)}`;
  });
  return open === null ? "" : `${path}V${floor}H${open}Z`;
}

export function priceChart(rows, unit = "유로") {
  const holder = h("div", { class: "chart" });
  const tip = h("div", { class: "tip", hidden: true });
  const note = h("p", { class: "chart-note" });
  const list = steps(rows);
  let drawn = 0;

  function showTip(step, cx, cy) {
    fill(tip,
      h("b", { text: `${price(step.value)} ${unit}` }),
      h("span", { text: step.row.label }),
      step.row.published ? h("span", { text: ` (${step.row.published} 게시)` }) : null,
    );
    tip.hidden = false;
    const half = tip.offsetWidth / 2;
    tip.style.left = `${Math.min(Math.max(cx, half), holder.clientWidth - half)}px`;
    tip.style.top = `${cy - 14}px`;
  }

  function draw() {
    const width = Math.max(holder.clientWidth, 280);
    if (width === drawn) return;
    drawn = width;
    const narrow = width < NARROW;
    const height = narrow ? 252 : 310;
    const box = { top: 30, right: list.length > 4 ? 62 : 22, bottom: narrow ? 44 : 32, left: 46 };
    const from = list[0].start;
    const to = list[list.length - 1].end;
    const axis = valueAxis(list.map((step) => step.value));
    const x = (at) => Math.round((box.left + ((at - from) / (to - from)) * (width - box.left - box.right)) * 10) / 10;
    const y = (value) => Math.round((box.top + (1 - (value - axis.min) / (axis.max - axis.min)) * (height - box.top - box.bottom)) * 10) / 10;
    const floor = height - box.bottom;
    const marks = labelled(list);
    const cut = cutNote(axis, unit);
    const last = list[list.length - 1];

    const cross = s("line", { class: "cross", y1: box.top, y2: floor, visibility: "hidden" });
    const svg = s("svg", { width, height, viewBox: `0 0 ${width} ${height}`, role: "group", "aria-label": `CBAM 인증서 가격 추세. ${list[0].row.label}부터 ${last.row.label}까지 ${list.length}개 기간. 값은 아래 표에 있습니다.` }, [
      s("g", { class: "grid" }, axis.ticks.map((tick) => s("line", { x1: box.left, x2: width - box.right, y1: y(tick), y2: y(tick) }))),
      s("g", { class: "axis" }, [
        ...axis.ticks.map((tick) => s("text", { x: box.left - 8, y: y(tick) + 4, "text-anchor": "end", text: tick })),
        s("line", { class: "base", x1: box.left, x2: width - box.right, y1: floor, y2: floor }),
        ...timeTicks(from, to, width - box.left - box.right, narrow).flatMap((tick) => {
          const anchor = x(tick.at) < box.left + 30 ? "start" : "middle";
          const name = (text, line) => s("text", { x: x(tick.at), y: floor + 20 + line * 15, "text-anchor": anchor, text });
          return narrow ? [name(tick.month, 0), tick.year ? name(tick.year, 1) : null] : [name([tick.year, tick.month].filter(Boolean).join(" "), 0)];
        }).filter(Boolean),
      ]),
      cut ? s("defs", {}, [s("linearGradient", { id: FADE, x1: 0, x2: 0, y1: 0, y2: 1 }, [s("stop", { class: "fade-from", offset: 0 }), s("stop", { class: "fade-to", offset: 1 })])]) : null,
      s("path", { class: "area", d: areaPath(list, x, y, floor), ...(cut ? { style: `fill: url(#${FADE})` } : {}) }),
      s("path", { class: "line", d: linePath(list, x, y), pathLength: 1 }),
      cross,
      s("circle", { class: "dot", cx: x(last.end), cy: y(last.value), r: 5 }),
      s("g", {}, list.map((step, index) => {
        if (!marks.has(index)) return null;
        const atEnd = index === list.length - 1 && list.length > 4;
        return atEnd
          ? s("text", { class: "label", x: x(step.end) + 10, y: y(step.value) + 4, text: price(step.value) })
          : s("text", { class: "label", x: (x(step.start) + x(step.end)) / 2, y: y(step.value) - 9, "text-anchor": "middle", text: price(step.value) });
      })),
      // 가리키는 자리는 선보다 넓게 잡는다: 칸의 너비 전체, 그림의 높이 전체
      s("g", {}, list.map((step) => {
        const left = x(step.start);
        const wide = Math.max(x(step.end) - left, 4);
        const middle = left + wide / 2;
        const hit = s("rect", { class: "hit", x: left, y: box.top, width: wide, height: floor - box.top, tabindex: 0, role: "img", "aria-label": `${step.row.label} ${price(step.value)} ${unit}${step.row.published ? `, ${step.row.published} 게시` : ""}` });
        const on = () => { cross.setAttribute("x1", middle); cross.setAttribute("x2", middle); cross.setAttribute("visibility", "visible"); showTip(step, middle, y(step.value)); };
        const off = () => { cross.setAttribute("visibility", "hidden"); tip.hidden = true; };
        hit.addEventListener("pointerenter", on);
        hit.addEventListener("pointerleave", off);
        hit.addEventListener("focus", on);
        hit.addEventListener("blur", off);
        return hit;
      })),
    ]);
    note.textContent = cut;
    holder.replaceChildren(...[svg, tip, cut ? note : null].filter(Boolean));
  }

  if (!list.length) return holder;
  new ResizeObserver(draw).observe(holder);
  return holder;
}
