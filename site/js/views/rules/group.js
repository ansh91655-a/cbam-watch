// 규제 목록의 한 묶음: 제목과 소개, 그 묶음의 규제. 아직 움직이는 규제는 줄(lines.js)로, 시행 중이거나 종료된 규제는 표(settled.js)로 놓는다.
import { stageOf } from "../../rules/stages.js";
import { h } from "../../ui/dom.js";
import { ruleLines } from "./lines.js";
import { settledTable } from "./settled.js";

const SETTLED = new Set(["live", "ended"]);
const settled = (rule) => SETTLED.has(stageOf(rule));

// 묶음의 규제를 줄과 표로 나눈다. 끝난 규제가 하나뿐이면 한 줄짜리 표를 따로 만들지 않고 줄에 함께 놓는다.
export function split(rules) {
  const done = rules.filter(settled);
  const open = rules.filter((rule) => !settled(rule));
  return open.length && done.length === 1 ? { open: rules, done: [] } : { open, done };
}

// lead: 묶음의 소개를 제목 아래에 적을지(한 묶음만 보는 화면에는 머리 띠에 이미 있다)
export function groupSection(group, rules, book, lead) {
  const { open, done } = split(rules);
  return h("section", { class: "stack", "aria-labelledby": `h-g-${group.code}` }, [
    h("div", { class: "sec-head" }, [h("h2", { id: `h-g-${group.code}`, text: group.name }), h("span", { class: "count", text: `${rules.length}건` })]),
    lead ? h("p", { class: "sec-lead", text: group.about }) : null,
    open.length ? ruleLines(open, book) : null,
    done.length ? settledTable(done, group.name) : null,
  ]);
}
