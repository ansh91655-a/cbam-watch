// 첫 신고 일정의 그림에서 달의 눈금 아래에 놓는 띠와, 그림 아래의 기간 설명. 자리의 셈은 roadmap/bars.js가 한다.
import { h } from "../../ui/dom.js";
import { basisLine } from "./basis.js";

const monthDay = (iso) => `${Number(iso.slice(5, 7))}월 ${Number(iso.slice(8, 10))}일`;
const rangeOf = (one) => `${monthDay(one.from)}~${one.from.slice(0, 4) === one.to.slice(0, 4) ? "" : `${one.to.slice(0, 4)}년 `}${monthDay(one.to)}`;

// 띠는 꾸밈으로 본다. 같은 내용을 그림 아래의 설명(periodList)이 글로 적는다.
export function bars(lanes) {
  if (!lanes.length) return null;
  return h("div", { class: "rm-lanes", "aria-hidden": "true" }, lanes.map(({ lane, bars: list }) => h("div", { class: "rm-lane", "data-lane": lane }, list.map((bar) =>
    h("div", { class: "rm-bar", "data-side": bar.side, "data-cut": bar.cut ? "true" : null, style: `left:${bar.left}%; width:${bar.width}%` }, [
      h("i"),
      h("span", { class: "rm-cap" }, [h("b", { text: bar.title }), bar.tight ? null : h("small", { text: rangeOf(bar) })]),
    ])))));
}

function period(one, lane) {
  return h("li", { "data-lane": lane }, [
    h("h3", {}, [h("i", { "aria-hidden": "true" }), h("span", { text: one.title })]),
    h("p", { class: "rm-range", text: `${one.from.slice(0, 4)}년 ${rangeOf(one)}` }),
    h("p", { class: "rm-about", text: one.text }),
    basisLine(one, one.refs),
  ]);
}

// 띠마다의 설명: 이름, 기간, 글, 근거
export function periodList(lanes) {
  if (!lanes.length) return null;
  return h("ul", { class: "rm-periods" }, lanes.flatMap(({ lane, bars: list }) => list.map((bar) => period(bar, lane))));
}
