// 큰 머리 아래쪽의 '앞으로 12개월' 일정 그림. 이번 달부터 열두 달을 한 줄의 띠로 그리고,
// 그 사이의 일정을 날짜 자리에 번호 점으로 찍은 뒤, 아래에 같은 번호의 칸으로 날짜와 이름을 적는다.
// 같은 날(달까지만 적힌 일정은 그달 1일)의 일정은 한 번호로 묶는다. 칸을 누르면 달력의 그 일정으로 간다.
import { caveatMark, splitCaveat } from "../../ui/caveat.js";
import { h } from "../../ui/dom.js";
import { countdown, koreanDate, today } from "../../ui/format.js";
import { icon } from "../../ui/icons.js";
import { eventId } from "../../ui/monthgrid.js";
import { groups, span } from "../../calendar/ahead.js";

const MONTHS = 12;

// 점끼리 너무 가까우면(띠 너비의 2.5% 안) 뒤의 점을 한 단 위로 올려 번호가 겹치지 않게 한다
const NEAR = 0.025;

function stop(group, index, place, lift) {
  const lead = group.events.find((event) => event.kind === "기한") || group.events[0];
  return h("a", {
    class: "ah-dot", href: `#calendar-${group.date.slice(0, 4)}.${eventId(lead)}`, style: `left:${place * 100}%`, "data-kind": lead.kind || null, "data-lift": lift ? "true" : null,
    title: `${koreanDate(lead.date)} ${lead.title}`, "aria-hidden": "true", tabindex: "-1", text: String(index + 1),
  });
}

function card(group, index) {
  const lead = group.events.find((event) => event.kind === "기한") || group.events[0];
  const { name, flag } = splitCaveat(lead.title);
  const more = group.events.length - 1;
  return h("li", {}, h("a", { class: "ah-card", href: `#calendar-${group.date.slice(0, 4)}.${eventId(lead)}`, "data-kind": lead.kind || null }, [
    h("span", { class: "ah-num", text: String(index + 1), "aria-hidden": "true" }),
    h("span", { class: "ah-when" }, [
      h("time", { datetime: String(lead.date), text: koreanDate(lead.date, false) }),   // 열두 달 안이라 달만으로 해가 갈린다(띠에 해를 적는다)
      h("span", { class: "ah-left", text: String(lead.date).length === 10 ? countdown(lead.date) : "" }),
    ]),
    h("span", { class: "ah-name" }, [name, caveatMark(flag)]),
    more > 0 ? h("span", { class: "ah-more", text: `같은 날 일정 ${more}건 더` }) : null,
  ]));
}

export function ahead(events) {
  const now = today();
  const range = span(now);
  const found = groups(events, now);
  const first = range.months[0];
  const last = range.months[MONTHS - 1];
  const lifted = new Set();
  const title = `앞으로 12개월 일정(${first.year}년 ${first.month}월~${last.year}년 ${last.month}월)`;
  const bar = h("div", { class: "ah-bar", "aria-hidden": "true" }, [
    h("div", { class: "ah-months" }, range.months.map((one, index) => h("span", { "data-year": one.month === 1 || index === 0 ? String(one.year) : null, text: `${one.month}월` }))),
    h("div", { class: "ah-line" }, [
      h("span", { class: "ah-today", style: `left:${range.at(now) * 100}%`, text: "오늘" }),
      ...found.map((group, index) => {
        const place = range.at(group.date);
        const lift = index > 0 && place - range.at(found[index - 1].date) < NEAR && !lifted.has(index - 1);
        if (lift) lifted.add(index);
        return stop(group, index, place, lift);
      }),
    ]),
  ]);
  return h("section", { class: "ahead", "aria-label": title }, [
    h("div", { class: "ah-head" }, [
      h("h2", {}, [icon("calendar", 16), h("span", { text: "앞으로 12개월 일정" })]),
      h("a", { href: `#calendar-${now.slice(0, 4)}`, text: "일정 전체" }),
    ]),
    bar,
    found.length
      ? h("ol", { class: "ah-cards" }, found.map(card))
      : h("p", { class: "ah-empty", text: "앞으로 12개월 안에 잡힌 일정이 없습니다." }),
  ]);
}
