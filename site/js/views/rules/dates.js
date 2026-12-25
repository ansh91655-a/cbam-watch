// '시행 중인 규정의 날짜' 표: 채택, 관보 게재, 적용 시작, 그 뒤의 개정·정정 규정과 정오표. 날짜는 원문에서 읽은 것이다(tools/publish/rule_dates.py).
import { stageOf } from "../../rules/stages.js";
import { h, table } from "../../ui/dom.js";
import { countdown, day, keepWhole } from "../../ui/format.js";
import { stackable } from "../../ui/stack.js";
import { numberOf } from "./map.js";
import { gistOf, ruleName, stageMark } from "./parts.js";

const time = (value) => (value ? h("time", { datetime: value, text: day(value) || value }) : h("span", { class: "ph-none", text: "-" }));

// 이후에 고친 것: 개정·정정 규정은 하나씩, 관보의 정오표는 건수와 가장 새 날짜로
function changed({ after, corrigenda: known }) {
  const corrigenda = known || [];   // null이면 정오표를 확인하지 않은 법령이다(표 아래의 글이 밝힌다)
  if (!after) return h("span", { class: "ph-none", text: "-" });   // 개정 기록을 받지 않는 법령(영국의 법률 등)
  if (!after.length && !corrigenda.length) return h("span", { class: "ph-none", text: "없음" });
  return [
    ...after.map((one) => h("span", { class: "rd-after" }, [one.published ? time(one.published) : null, h("span", { text: `${one.verb} ${keepWhole(`(EU) ${one.by}`)}${one.only ? ` (${one.only}본)` : ""}` })])),
    corrigenda.length ? h("span", { class: "rd-after" }, [time(corrigenda[corrigenda.length - 1]), h("span", { text: corrigenda.length > 1 ? `정오표(모두 ${corrigenda.length}건)` : "정오표" })]) : null,
  ];
}

function row(rule) {
  const { dates } = rule;
  const start = dates.applies || dates.force;
  return h("tr", {}, [
    h("th", { scope: "row" }, [h("a", { href: `#rules-${rule.id}` }, ruleName(rule)), h("span", { class: "rd-doc", text: keepWhole(numberOf(rule)) }), stageOf(rule) === "ended" ? stageMark(rule) : null]),
    h("td", { class: "rd-gist" }, [gistOf(rule), rule.nextDate ? h("p", { class: "rd-next" }, [h("b", { text: `${day(rule.nextDate) || rule.nextDate}${countdown(rule.nextDate) ? ` (${countdown(rule.nextDate)})` : ""}` }), ` ${rule.next || ""}`]) : null]),
    h("td", {}, time(dates.adopted)),
    h("td", {}, time(dates.published)),
    h("td", { class: "rd-start" }, [time(start), dates.later.length ? h("span", { class: "rd-later" }, ["일부 조문은 이후 적용: ", ...dates.later.flatMap((one, index) => [index ? ", " : "", time(one)])]) : null]),
    h("td", { class: "rd-changed", "data-none": (dates.after || []).length || (dates.corrigenda || []).length ? null : "" }, changed(dates)),
  ]);
}

export const datedRules = (rules) => rules.filter((rule) => rule.dates && ["live", "ended"].includes(stageOf(rule)))
  .sort((a, b) => (stageOf(a) === "ended") - (stageOf(b) === "ended"));

export function dateTable(rules, name) {
  const wrap = stackable(table(["규정명", "내용", "채택", "관보 게재", "적용 시작", "이후 개정·정정"], rules.map(row), name));
  wrap.classList.add("date-table");
  return wrap;
}

// 정오표를 어디까지 확인했는지(tools/publish/rule_dates.py의 머리글)
export const dateNote = () => h("p", { class: "rule-note", text: "'없음'은 해당 규정을 개정하거나 정정한 규정이 확인되지 않았다는 뜻입니다. 관보의 정오표는 CBAM 규정과 개정 규정 (EU) 2025/2083의 것만 확인했습니다." });

export function dateBlock(rules) {
  const rows = datedRules(rules).filter((rule) => stageOf(rule) === "live");   // 끝난 규정은 구성도와 묶음의 화면에 있다
  if (!rows.length) return null;
  return h("section", { class: "stack", "aria-labelledby": "h-dates" }, [
    h("div", { class: "sec-head" }, [h("h2", { id: "h-dates", text: "시행 중인 규정의 날짜" }), h("span", { class: "count", text: `${rows.length}건` })]),
    dateTable(rows, "시행 중인 규정의 날짜"),
    dateNote(),
  ]);
}
