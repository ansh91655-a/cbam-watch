// 규제 목록의 한 묶음: 제목과 건수, 그 묶음의 규제.
// 법령이 만들어지는 길에 있는 규제(절차를 시기로 나눌 수 있는 것)는 '진행 단계와 날짜' 표(phases.js)로, 원문에서 날짜를 읽은 규정은 날짜 표(dates.js)로 놓는다.
// 분쟁처럼 그 표에 들지 않는 것은 줄(lines.js)로, 날짜를 읽지 못한 끝난 규제는 표(settled.js)로 놓는다.
import { stageOf } from "../../rules/stages.js";
import { h } from "../../ui/dom.js";
import { datedRules, dateNote, dateTable } from "./dates.js";
import { ruleLines } from "./lines.js";
import { openRules, phaseNote, phaseTable } from "./phases.js";
import { settledTable } from "./settled.js";

const SETTLED = new Set(["live", "ended"]);
const settled = (rule) => SETTLED.has(stageOf(rule));

// 묶음의 규제를 줄과 표로 나눈다. 끝난 규제가 하나뿐이면 한 줄짜리 표를 따로 만들지 않고 줄에 함께 놓는다.
export function split(rules) {
  const done = rules.filter(settled);
  const open = rules.filter((rule) => !settled(rule));
  return open.length && done.length === 1 ? { open: rules, done: [] } : { open, done };
}

// book: 입법 절차의 자료(줄마다 적용 절차와 현재의 세부 단계를 적는다)
export function groupSection(group, rules, book) {
  const moving = openRules(rules, book);
  const dated = datedRules(rules);
  const { open, done } = split(rules.filter((rule) => !moving.includes(rule) && !dated.includes(rule)));
  return h("section", { class: "stack", "aria-labelledby": `h-g-${group.code}` }, [
    h("div", { class: "sec-head" }, [h("h2", { id: `h-g-${group.code}`, text: group.name }), h("span", { class: "count", text: `${rules.length}건` })]),
    moving.length ? phaseTable(moving, book, `${group.name}: 진행 단계와 날짜`, { wide: true }) : null,
    moving.length ? phaseNote() : null,
    dated.length ? dateTable(dated, `${group.name}: 날짜`) : null,
    dated.length ? dateNote(dated) : null,
    open.length ? ruleLines(open, book) : null,
    done.length ? settledTable(done, group.name) : null,
  ]);
}
