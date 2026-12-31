// 앞으로 12개월 일정: 이번 달부터 열두 달을 한 줄로 긋고 일정이 있는 날을 점으로 찍는다. 그 가운데 여섯 날은 선 아래에 날짜, 남은 날 수, 이름을 적어 점과 잇는다(고르는 셈은 home/deadlines.js).
// 점이나 이름을 누르면 일정 화면의 그 일정으로 간다. 좁은 화면에서는 선을 세우고 여섯 날만 차례로 적는다(deadlines.css).
import { ahead as aheadSpan } from "../../calendar/span.js";
import { daysIn, named, others, whose } from "../../home/deadlines.js";
import { caveatMark, splitCaveat } from "../../ui/caveat.js";
import { h } from "../../ui/dom.js";
import { countdown, koreanDate, today } from "../../ui/format.js";
import { eventHref } from "../../ui/monthgrid.js";
import { s } from "../../ui/svg.js";
import { section } from "./section.js";

const COUNT = 6;
const OTHERS = 3;
const NEAR_ROWS = 7;
const KEY = [["기한", "기한"], ["시행", "시행, 입법, 행사, 예정"], ["가격", "가격 게시"]];
const keyOf = (kind) => (kind === "기한" || kind === "가격" ? kind : "시행");   // 그 밖의 일정은 같은 점으로 찍는다
const percent = (value) => `${Math.round(value * 10000) / 100}%`;
const isMonth = (one) => String(one.date).length === 7;   // 날이 정해지지 않고 달만 적힌 일정. 점을 마름모로 찍는다
const dateText = (date) => (String(date).length === 7 ? `${koreanDate(date)} 중` : koreanDate(date));

function months(span) {
  return h("div", { class: "dl-months", "aria-hidden": "true" }, span.months.map((one, index) => h("span", {}, [
    h("b", { text: `${one.month}월` }), index === 0 || one.month === 1 ? h("small", { text: `${one.year}년` }) : null,
  ])));
}

function dot(one, shown) {
  const name = `${dateText(one.date)} ${one.title}${one.more ? ` 외 ${one.more}건` : ""}`;
  const isNamed = shown.includes(one);   // 이름을 적은 날은 아래 칸이 같은 곳으로 가므로 점은 초점을 받지 않는다
  return h("a", { class: "dl-dot", href: eventHref(one.event), "data-kind": one.kind, "data-named": isNamed ? "" : null, "data-month": isMonth(one) ? "" : null, style: `left:${percent(one.at)}`, title: name, "aria-label": name, tabindex: isNamed ? "-1" : null });
}

// 점에서 그 아래 칸으로 내려가는 선. 가로는 비율이라 화면 너비가 바뀌어도 따라간다
function leaders(shown) {
  return s("svg", { class: "dl-leaders", viewBox: "0 0 100 44", preserveAspectRatio: "none", "aria-hidden": "true" }, shown.map((one, index) =>
    s("path", { d: `M${one.at * 100} 0V10L${(index / COUNT) * 100} 30V44`, pathLength: 1, style: `--n:${index}` })));
}

function column(one, index) {
  const who = whose(one.tops);
  return h("li", { "data-kind": one.kind, style: `--n:${index}` }, h("a", { href: eventHref(one.event) }, [
    h("time", { datetime: one.date, text: dateText(one.date) }),
    String(one.date).length === 10 ? h("b", { class: "dl-left", text: countdown(one.date) }) : null,
    ...one.tops.map((event) => {
      const { name, flag } = splitCaveat(event.title);
      return h("span", { class: "dl-name" }, [name, caveatMark(flag)]);
    }),
    who.length ? h("span", { class: "dl-who", text: who.join(", ") }) : null,
    one.more ? h("span", { class: "dl-more", text: `외 ${one.more}건` }) : null,
  ]));
}

// 칸을 차지하지 않은 날 가운데 가까운 것. 하루에 여러 건이 있으면 모두 적는다
function near(list) {
  if (!list.length) return null;
  return h("div", { class: "dl-near" }, [
    h("h3", { text: "그 밖의 가까운 일정" }),
    h("ol", {}, list.map((one) => h("li", {}, [
      h("time", { datetime: one.date, text: dateText(one.date) }),
      h("ul", {}, one.events.slice(0, NEAR_ROWS).map((event) => {
        const { name, flag } = splitCaveat(event.title);
        return h("li", {}, h("a", { href: eventHref(event) }, [name, caveatMark(flag)]));
      })),
    ]))),
  ]);
}

export function ahead(events) {
  const now = today();
  const span = aheadSpan(now);
  const days = daysIn(span, events, now);
  const shown = named(days, COUNT);
  if (!shown.length) return null;
  return section("ahead", { id: "h-ahead", title: "앞으로 12개월 일정", href: "#calendar", more: "일정 모두 보기" }, [
    h("div", { class: "dl" }, [
      months(span),
      h("div", { class: "dl-track" }, [h("i", { class: "dl-line" }), h("i", { class: "dl-today", style: `left:${percent(span.at(now))}` }), ...days.map((one) => dot(one, shown))]),
      leaders(shown),
      h("ol", { class: "dl-days" }, shown.map(column)),
      h("p", { class: "dl-key" }, [...KEY.filter(([kind]) => days.some((one) => keyOf(one.kind) === kind)).map(([kind, text]) => h("span", {}, [h("i", { "data-kind": kind }), text])), days.some(isMonth) ? h("span", {}, [h("i", { "data-kind": "시행", "data-month": "" }), "월 단위 일정"]) : null, h("span", {}, [h("i", { class: "dl-key-today" }), `오늘 ${koreanDate(now, false)}`])]),
      near(others(days, shown, OTHERS)),
    ]),
  ]);
}
