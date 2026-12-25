// 규제 전체 화면의 끝에 놓는 짧은 칸: 분쟁과 통상 협의, 종료된 건.
import { stageOf } from "../../rules/stages.js";
import { h } from "../../ui/dom.js";
import { gistOf, ruleName, stageMark } from "./parts.js";

export function closing(rules) {
  const rows = rules.filter((rule) => ["dispute", "ended"].includes(stageOf(rule)));
  if (!rows.length) return null;
  return h("section", { class: "stack", "aria-labelledby": "h-closing" }, [
    h("div", { class: "sec-head" }, [h("h2", { id: "h-closing", text: "분쟁과 종료된 건" }), h("span", { class: "count", text: `${rows.length}건` })]),
    h("ul", { class: "closing", role: "list" }, rows.map((rule) => h("li", { "data-tone": rule.tone }, [stageMark(rule), h("h3", {}, h("a", { href: `#rules-${rule.id}` }, ruleName(rule))), gistOf(rule)]))),
  ]);
}
