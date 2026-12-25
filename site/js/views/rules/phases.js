// '진행 단계와 날짜' 표: 아직 끝나지 않은 규제를 한 줄에 하나씩, 다섯 시기(rules/phases.js)를 열로 놓는다.
// 칸마다 상태의 점, 그 시기에 마친 단계와 날짜를 적고, 점은 선으로 이어 어디까지 왔는지 보이게 한다. 모양은 css/rule-dates.css에 있다.
import { kindOf } from "../../procedure/model.js";
import { PHASES, phasesOf } from "../../rules/phases.js";
import { stageOf, toneOf } from "../../rules/stages.js";
import { h, table, unsplit } from "../../ui/dom.js";
import { countdown, day, keepWhole, today } from "../../ui/format.js";
import { numberOf } from "./map.js";
import { gistOf, ruleName, stageMark } from "./parts.js";

const OPEN = new Set(["progress", "adopted"]);
const WORDS = { done: "완료", now: "현재", next: "다음", todo: "남음", skip: "따로 구분하지 않는 시기" };

// 이 표에 놓는 규제: 시기로 나눌 수 있는 절차를 따르는 것만(나눌 수 없으면 부른 쪽이 줄이나 표로 놓는다. 빠지는 규제가 없게 한다). book은 입법 절차의 자료다.
// 다음 날짜가 있는 것을 가까운 차례로, 그다음은 많이 나아간 것부터
export function openRules(rules, book) {
  const dated = (rule) => Boolean(rule.nextDate) && rule.nextDate >= today();
  const far = (rule) => (rule.progress ? rule.progress.passed / rule.progress.total : 0);
  return rules.filter((rule) => OPEN.has(stageOf(rule)) && rule.progress && !rule.progress.finished && phasesOf(kindOf(book, rule.progress.kind), rule))
    .sort((a, b) => dated(b) - dated(a) || (dated(a) ? a.nextDate.localeCompare(b.nextDate) : far(b) - far(a)));
}

// 날짜가 없는 칸의 말
function blank(phase) {
  if (phase.state === "skip") return "-";
  if (phase.state === "done") return "완료";
  return phase.state === "now" ? "" : "미정";
}

const time = (date) => h("time", { datetime: date, text: day(date) || date });

function cell(phase, rule) {
  const planned = phase.state === "next" && phase.key === "apply" && rule.nextDate ? rule.nextDate : "";
  const date = phase.date || planned;
  return h("td", { class: "ph", "data-state": phase.state, "data-passed": phase.passed ? "" : null, "data-label": phase.name }, [
    h("span", { class: "ph-dot", "aria-hidden": "true" }),
    h("span", { class: "ph-in" }, [
      !date && blank(phase) === WORDS[phase.state] ? null : h("span", { class: "sr", text: `${WORDS[phase.state]}. ` }),
      phase.beside ? h("span", { class: "ph-beside" }, [time(phase.beside.date), ` ${phase.beside.step}`]) : null,
      date ? time(date) : blank(phase) ? h("span", { class: "ph-none", text: blank(phase) }) : null,
      phase.step ? h("span", { class: "ph-step", text: phase.step }) : null,
      phase.ahead ? h("span", { class: "ph-ahead" }, [h("em", { text: WORDS[phase.aheadState] }), ` ${phase.ahead}`]) : null,
    ]),
  ]);
}

function row(rule, book, names, wide) {
  const phases = phasesOf(kindOf(book, rule.progress.kind), rule);
  return h("tr", { "data-tone": toneOf(rule) }, [
    h("th", { scope: "row" }, [
      h("a", { href: `#rules-${rule.id}` }, names[rule.id] ? unsplit(names[rule.id]) : ruleName(rule)),
      h("span", { class: "ph-doc", text: keepWhole(numberOf(rule)) }), stageMark(rule),
      wide ? gistOf(rule) : null,
    ]),
    ...phases.map((phase) => cell(phase, rule)),
    h("td", { class: "ph-next", "data-label": "다음 일정" }, rule.nextDate
      ? [countdown(rule.nextDate) ? h("b", { text: countdown(rule.nextDate) }) : null, time(rule.nextDate), h("span", { class: "ph-what", text: rule.nextTitle || rule.next || "" })]
      : h("span", { class: "ph-none", text: "날짜 미정" })),
  ]);
}

// wide: 규제를 한 줄로 푼 말까지 적는다(묶음의 화면). names: 구성도에 적은 짧은 이름({ 규제 id: 이름 }). 없으면 규제의 이름을 그대로 쓴다
export function phaseTable(rules, book, name, { names = {}, wide = false } = {}) {
  const wrap = table(["규제명", ...PHASES.map((phase) => phase.name), "다음 일정"], rules.map((rule) => row(rule, book, names, wide)), name);
  wrap.classList.add("phase-table");
  return wrap;
}

// 표를 읽는 법
export const phaseNote = () => h("p", { class: "rule-note", text: "날짜는 그 시기에 끝난 마지막 단계의 날입니다. '-'는 해당 절차에서 따로 구분하지 않는 시기입니다." });

export function phaseBlock(rules, book, names) {
  const rows = openRules(rules, book);
  if (!rows.length) return null;
  return h("section", { class: "stack", "aria-labelledby": "h-phases" }, [
    h("div", { class: "sec-head" }, [h("h2", { id: "h-phases", text: "진행 단계와 날짜" }), h("span", { class: "count", text: `${rows.length}건` }), h("a", { href: "#calendar", text: "일정 모두 보기" }), h("a", { href: "#procedure", text: "단계별 의미 보기" })]),
    phaseTable(rows, book, "진행 중인 규제의 단계와 날짜", { names }),
    phaseNote(),
  ]);
}
