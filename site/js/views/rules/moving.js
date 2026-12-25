// 규제 전체 화면의 '진행 중인 규제': 규제마다 따르는 절차를 한 줄의 길로 그려, 어디까지 왔는지 나란히 견주어 보게 한다.
// 채택 전인 것과 채택되어 시행을 기다리는 것만 놓는다. 시행이 가까운 것부터, 그다음은 많이 나아간 것부터.
import { stageOf } from "../../rules/stages.js";
import { h } from "../../ui/dom.js";
import { today } from "../../ui/format.js";
import { stepper } from "../../ui/stepper.js";
import { gistOf, nextDay, ruleName, stageMark } from "./parts.js";
import { soonest } from "./soon.js";

const MOVING = new Set(["progress", "adopted"]);
const far = (rule) => (rule.path && rule.path.length ? rule.at / (rule.path.length - 1) : 0);
const dated = (rule) => Boolean(rule.nextDate) && rule.nextDate >= today();

export const moving = (rules) => rules.filter((rule) => MOVING.has(stageOf(rule)))
  .sort((a, b) => dated(b) - dated(a) || (dated(a) ? a.nextDate.localeCompare(b.nextDate) : far(b) - far(a)));

// told: 맨 위의 날짜 칸에서 그 날 무슨 일이 있는지 이미 적은 규제들. 나머지는 날짜 아래에 적는다(잠정 날짜를 확정된 날로 읽지 않게)
function row(rule, told) {
  return h("li", { class: "track", "data-tone": stageOf(rule) === "adopted" ? "adopted" : rule.tone || "progress" }, [
    h("div", { class: "track-name" }, [h("h3", {}, h("a", { href: `#rules-${rule.id}` }, ruleName(rule))), gistOf(rule)]),
    h("div", { class: "track-way" }, (rule.path || []).length ? stepper(rule.path, rule.at) : null),
    h("div", { class: "track-next" }, [stageMark(rule),
      rule.nextDate ? nextDay(rule) : h("span", { text: "다음 날짜 미정" }),
      rule.nextDate && rule.next && !told.includes(rule) ? h("p", { text: rule.next }) : null]),
  ]);
}

export function movingBlock(rules) {
  const rows = moving(rules);
  const told = soonest(rules);
  if (!rows.length) return null;
  return h("section", { class: "stack", "aria-labelledby": "h-moving" }, [
    h("div", { class: "sec-head" }, [h("h2", { id: "h-moving", text: "진행 중인 규제" }), h("span", { class: "count", text: `${rows.length}건` })]),
    h("ul", { class: "tracks", role: "list" }, rows.map((rule) => row(rule, told))),
  ]);
}
