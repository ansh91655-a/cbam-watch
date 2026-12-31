// 규제 목록의 줄: 단계 표(phases.js)에 들지 않는 규제(분쟁과 통상 협의, 따르는 절차를 적지 않은 것)를 한 판에 한 줄씩 놓는다.
// 왼쪽에 현재 단계와 규제명, 가운데에 현재 상황, 오른쪽에 절차의 진행과 다음 단계. 모양은 css/rulelist.css에 있다.
import { h } from "../../ui/dom.js";
import { day } from "../../ui/format.js";
import { stepper } from "../../ui/stepper.js";
import { documentNumber, lastDate, nextLine, ruleName, stageMark } from "./parts.js";
import { toneOf } from "../../rules/stages.js";
import { stepLine } from "./steps.js";

function line(rule, book) {
  const last = lastDate(rule);
  return h("article", { class: "rule-line", "data-tone": toneOf(rule) }, [
    h("div", { class: "rl-name" }, [
      stageMark(rule),
      h("h3", {}, h("a", { href: `#rules-${rule.id}` }, ruleName(rule))),
      h("p", { class: "rl-doc", text: documentNumber(rule) }),
      h("p", { class: "meta-line" }, [h("span", { text: rule.kind }), last ? h("span", { text: `최근 변경 ${day(last) || last}` }) : null]),
    ]),
    h("div", { class: "rl-now" }, [
      h("p", { class: "rule-status", text: rule.status }),
      h("p", { class: "rl-more ref-links" }, h("a", { href: `#rules-${rule.id}`, "aria-label": `${rule.name}: 연혁과 원문 보기`, text: "연혁과 원문 보기" })),
    ]),
    h("div", { class: "rl-steps" }, [
      rule.path && rule.path.length ? stepper(rule.path, rule.at, true) : null,
      stepLine(rule, book),
      nextLine(rule),
    ]),
  ]);
}

// book: 입법 절차의 자료(줄마다 적용 절차와 현재의 세부 단계를 적는다)
export function ruleLines(rules, book) {
  return h("div", { class: "rule-lines" }, rules.map((rule) => line(rule, book)));
}
