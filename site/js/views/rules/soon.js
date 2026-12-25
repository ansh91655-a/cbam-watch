// 규제 전체 화면의 맨 위: 날짜가 정해진 다음 단계를 가까운 것부터 날짜 칸으로 놓는다. 없으면 null.
import { h } from "../../ui/dom.js";
import { daysUntil, koreanDate, today } from "../../ui/format.js";
import { ruleName } from "./parts.js";

const FEW = 4;
const dday = (date) => (daysUntil(date) === 0 ? "오늘" : `D-${daysUntil(date)}`);

// 날짜 칸에 놓는 규제: 날짜가 정해진 것 가운데 가까운 몇 건
export function soonest(rules) {
  const now = today();
  return rules.filter((rule) => rule.nextDate && rule.nextDate >= now).sort((a, b) => a.nextDate.localeCompare(b.nextDate)).slice(0, FEW);
}

export function soonBlock(rules) {
  const rows = soonest(rules);
  if (!rows.length) return null;
  return h("section", { class: "stack", "aria-labelledby": "h-soon" }, [
    h("div", { class: "sec-head" }, [h("h2", { id: "h-soon", text: "다가오는 규제 일정" }), h("a", { href: "#calendar", text: "일정 모두 보기" })]),
    h("ol", { class: "soon", role: "list", "data-n": rows.length }, rows.map((rule) => h("li", { "data-near": rule.nextDate === rows[0].nextDate ? "" : null }, [
      h("p", { class: "soon-day" }, [h("b", { text: dday(rule.nextDate) }), h("time", { datetime: rule.nextDate, text: koreanDate(rule.nextDate) })]),
      h("h3", {}, h("a", { href: `#rules-${rule.id}` }, ruleName(rule))),
      h("p", { class: "soon-what", text: rule.next }),
    ]))),
  ]);
}
