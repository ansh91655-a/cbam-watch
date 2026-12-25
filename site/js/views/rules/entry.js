// 규제 하나를 목록에 놓는 칸: 왼쪽에 단계와 규제명, 한 줄 풀이, 오른쪽에 핵심 수치. 아직 움직이는 규제에는 절차의 길을 함께 그린다.
// 핵심 수치가 없는 규제에는 그 자리에 현재 상황을 적는다.
import { stageOf } from "../../rules/stages.js";
import { h } from "../../ui/dom.js";
import { countdown, day, koreanDate, today } from "../../ui/format.js";
import { stepper } from "../../ui/stepper.js";
import { factList } from "./glance.js";
import { documentNumber, gistOf, lastDate, ruleName, stageMark } from "./parts.js";

const FACTS = 3;
const SETTLED = new Set(["live", "ended"]);

function entry(rule) {
  const last = lastDate(rule);
  const facts = ((rule.glance || {}).facts || []).slice(0, FACTS);
  const going = !SETTLED.has(stageOf(rule)) && rule.path && rule.path.length;
  const next = rule.nextDate && rule.nextDate >= today() ? h("p", { class: "entry-next" }, [h("b", { text: "다음 일정" }), h("time", { datetime: rule.nextDate, text: `${koreanDate(rule.nextDate)}, ${countdown(rule.nextDate)}` })]) : null;
  return h("article", { class: "entry", "data-tone": rule.tone || "progress" }, [
    h("div", { class: "entry-name" }, [
      stageMark(rule),
      h("h3", {}, h("a", { href: `#rules-${rule.id}` }, ruleName(rule))),
      gistOf(rule),
      h("p", { class: "entry-doc", text: documentNumber(rule) }),
      h("p", { class: "meta-line" }, [h("span", { text: rule.kind }), last ? h("span", { text: `최근 변경 ${day(last) || last}` }) : null]),
    ]),
    h("div", { class: "entry-body" }, [
      facts.length ? factList(facts) : h("p", { class: "rule-status", text: rule.status }),
      going ? stepper(rule.path, rule.at, false) : null,
      next,
    ]),
  ]);
}

export const entries = (rules) => h("div", { class: "entries" }, rules.map(entry));

// 전체 화면의 끝에 놓는 짧은 칸: 분쟁과 통상 협의, 종료된 건
export function closing(rules) {
  const rows = rules.filter((rule) => ["dispute", "ended"].includes(stageOf(rule)));
  if (!rows.length) return null;
  return h("section", { class: "stack", "aria-labelledby": "h-closing" }, [
    h("div", { class: "sec-head" }, [h("h2", { id: "h-closing", text: "분쟁과 종료된 건" }), h("span", { class: "count", text: `${rows.length}건` })]),
    h("ul", { class: "closing", role: "list" }, rows.map((rule) => h("li", { "data-tone": rule.tone }, [stageMark(rule), h("h3", {}, h("a", { href: `#rules-${rule.id}` }, ruleName(rule))), gistOf(rule)]))),
  ]);
}
