// 해마다 되풀이되는 일: 열두 달의 고리 위에 날짜를 점으로 찍고 번호를 단다. 번호의 풀이는 옆(좁은 자리에서는 아래)의 목록에 있다.
import { h } from "../../ui/dom.js";
import { s } from "../../ui/svg.js";

const SIZE = 340;
const MID = SIZE / 2;
const RADIUS = 112;
const NUMBER = 146;       // 번호를 놓는 반지름
const APART = 11.5;       // 번호끼리 떨어지는 가장 작은 각도
const DAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
const YEAR = 365;

// "09-30" → 그해의 몇째 날인지로 본 각도(1월 1일이 맨 위, 시계 방향)
export function angle(date) {
  const [month, day] = String(date).split("-").map(Number);
  return ((DAYS.slice(0, month - 1).reduce((sum, one) => sum + one, 0) + day - 0.5) / YEAR) * 360;
}

// 가까운 번호를 서로 밀어 겹치지 않게 한다. 차례는 바꾸지 않는다
export function spreadOut(angles, apart = APART) {
  const placed = [...angles];
  for (let round = 0; round < 60; round += 1) {
    let moved = false;
    for (let at = 1; at < placed.length; at += 1) {
      const gap = placed[at] - placed[at - 1];
      if (gap < apart - 0.01) {
        placed[at - 1] -= (apart - gap) / 2;
        placed[at] += (apart - gap) / 2;
        moved = true;
      }
    }
    if (!moved) break;
  }
  return placed;
}

const point = (degree, radius) => {
  const turn = ((degree - 90) * Math.PI) / 180;
  return [Math.round((MID + radius * Math.cos(turn)) * 10) / 10, Math.round((MID + radius * Math.sin(turn)) * 10) / 10];
};

function arc(from, to, radius) {
  const [x1, y1] = point(from, radius);
  const [x2, y2] = point(to, radius);
  return `M${x1} ${y1}A${radius} ${radius} 0 ${to - from > 180 ? 1 : 0} 1 ${x2} ${y2}`;
}

const dayText = (date) => { const [month, day] = date.split("-").map(Number); return `${month}월 ${day}일`; };
export const ringWhen = (mark) => mark.when || `${mark.dates.map(dayText).join(", ")}${mark.edge || ""}`;

export function ring(figure) {
  const marks = figure.marks || [];
  const center = figure.center || {};
  const spots = marks.flatMap((mark, at) => mark.dates.map((date) => ({ at, tone: mark.tone, degree: angle(date) }))).sort((one, two) => one.degree - two.degree);
  const placed = spreadOut(spots.map((spot) => spot.degree));
  let start = 0;
  const months = DAYS.map((days, at) => {
    const [from, to] = [start, start + (days / YEAR) * 360];
    start = to;
    const [x, y] = point((from + to) / 2, RADIUS - 27);
    return s("g", { class: "fig-month", "data-quarter": Math.floor(at / 3) % 2 ? "even" : "odd" }, [
      s("path", { d: arc(from + 1.1, to - 1.1, RADIUS) }), s("text", { x, y: y + 4, "text-anchor": "middle", text: `${at + 1}월` }),
    ]);
  });
  return h("div", { class: "fig-ring" }, [
    h("div", { class: "fig-ring-plot", "aria-hidden": "true" }, [
      s("svg", { viewBox: `0 0 ${SIZE} ${SIZE}` }, [
        ...months,
        ...spots.map((spot, at) => {
          const [x1, y1] = point(spot.degree, RADIUS);
          const [x2, y2] = point(placed[at], NUMBER);
          return s("g", { class: "fig-ring-mark", "data-tone": spot.tone || null, style: `--k:${at}` }, [
            s("line", { x1, y1, x2, y2 }), s("circle", { class: "fig-ring-dot", cx: x1, cy: y1, r: 5 }),
            s("circle", { class: "fig-ring-no", cx: x2, cy: y2, r: 13 }), s("text", { x: x2, y: y2 + 4.4, "text-anchor": "middle", text: spot.at + 1 }),
          ]);
        }),
      ]),
      h("p", { class: "fig-ring-center" }, [h("strong", { text: center.title }), center.text ? h("span", { text: center.text }) : null]),
    ]),
    h("ol", { class: "fig-ring-list" }, marks.map((mark, at) => h("li", { "data-tone": mark.tone || null }, [
      h("span", { class: "fig-rel-no", "aria-hidden": "true", text: at + 1 }),
      h("span", {}, [
        h("span", { class: "fig-when", text: ringWhen(mark) }),
        mark.href ? h("a", { href: mark.href }, h("strong", { text: mark.title })) : h("strong", { text: mark.title }),
        mark.text ? h("span", { class: "fig-text", text: mark.text }) : null,
      ]),
    ]))),
  ]);
}
