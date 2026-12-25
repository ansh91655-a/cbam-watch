// 규제 화면의 구성도: 기본법에서 갈래로 나뉘고, 갈래마다 규제가 칸으로 달린다. 칸에는 짧은 이름, 문서 번호, 현재 단계와 그 날짜를 적는다.
// 무엇을 어디에 놓는지는 data/rulemap.json이 정하고, 선은 CSS가 그린다(css/rule-map.css).
import { stageOf, toneOf } from "../../rules/stages.js";
import { h, unsplit } from "../../ui/dom.js";
import { day, keepWhole } from "../../ui/format.js";

// 칸에 적는 문서 번호: 법령 번호가 있으면 첫 번호, 없으면 공식 이름의 첫 토막
export function numberOf(rule) {
  const law = String(rule.official || "").match(/\(EU\) \d{4}\/\d+/);
  return law && ["live", "ended"].includes(stageOf(rule)) ? law[0] : String(rule.official || "").split(" · ")[0].split(": ")[0].split(",")[0];
}

// 절차의 단계가 마지막으로 나아간 날. 규제의 연혁에는 함께 다루는 다른 제안이나 발표도 들어 있어, 절차를 따르는 규제는 단계에 이어진 사건만 본다
function movedOn(rule) {
  const steps = rule.progress ? rule.progress.steps.flatMap((step) => step.events || []) : [];
  const days = (steps.length ? steps.map((index) => rule.timeline[index]) : rule.timeline).map((event) => event.date);
  return days.sort().pop() || "";
}

// 칸의 날짜: 시행 중이면 적용이 시작된 날, 다음 날짜가 있으면 그 날(확정되지 않은 날은 잠정으로 적는다), 없으면 단계가 마지막으로 나아간 날.
// 효력이 끝난 법령에는 적지 않는다(마지막 기록이 끝난 날로 읽힌다)
export function when(rule) {
  const stage = stageOf(rule);
  if (stage === "live" && rule.dates) return { date: rule.dates.applies || rule.dates.force, tail: "적용", next: rule.nextDate || "" };
  if (rule.nextDate) return { date: rule.nextDate, tail: (rule.nextTitle || rule.next || "").includes("잠정") ? "다음 일정(잠정)" : "다음 일정" };
  if (stage === "ended" && rule.dates) return null;
  const date = movedOn(rule);
  return date ? { date, tail: stage === "ended" ? "" : "단계 변경" } : null;
}

// 칸에 적는 현재 단계. 날짜는 옆에 따로 적으므로 단계의 이름에 든 날짜("2027년 1월 1일 시행 예정")는 뺀다
const stateName = (rule) => (rule.tone === "live" ? "시행 중" : rule.stage.replace(/^\d{4}년 \d{1,2}월 \d{1,2}일 /, ""));

// 구성도에 적은 짧은 이름: { 규제 id: 이름 }. 날짜 표들이 같은 이름을 쓴다
export function shortNames(map) {
  if (!map) return {};
  const placed = [map.root, ...map.root.also, ...map.rows.flatMap((line) => line.branches.flatMap((branch) => branch.rules))];
  return Object.fromEntries(placed.map((one) => [one.id, one.name]));
}

function leaf(rule, name) {
  const at = when(rule);
  return h("li", {}, h("a", { class: "rmap-leaf", href: `#rules-${rule.id}`, "data-tone": toneOf(rule) }, [
    h("strong", {}, unsplit(name)),
    h("span", { class: "rmap-doc", text: keepWhole(numberOf(rule)) }),
    h("span", { class: "rmap-state" }, [h("b", { text: stateName(rule) }), at ? h("span", { text: `${day(at.date) || at.date} ${at.tail}`.trim() }) : null]),
    at && at.next ? h("span", { class: "rmap-next", text: `${day(at.next) || at.next} 다음 일정` }) : null,
  ]));
}

function row(line, byId, index) {
  return h("div", { class: "rmap-row", "data-first": index ? null : "" }, [
    index ? h("h3", { class: "rmap-row-name", text: line.name }) : null,
    h("ul", { class: "rmap-branches", style: `--n:${line.branches.length}`, role: "list" }, line.branches.map((branch) => h("li", { class: "rmap-branch" }, [
      h(index ? "h4" : "h3", { class: "rmap-head" }, [h("strong", { text: branch.name }), h("span", { class: "n", text: branch.rules.length })]),
      h("ul", { class: "rmap-leaves", role: "list" }, branch.rules.map((one) => leaf(byId.get(one.id), one.name))),
    ]))),
  ]);
}

export function mapBlock(rules, map) {
  if (!map) return null;
  const byId = new Map(rules.map((rule) => [rule.id, rule]));
  const base = byId.get(map.root.id);
  return h("section", { class: "stack", "aria-labelledby": "h-map" }, [
    h("div", { class: "sec-head" }, [h("h2", { id: "h-map", text: "규제 구성도" }), h("span", { class: "count", text: `${rules.length}건` })]),
    h("p", { class: "sec-lead", text: "시행 중인 규정에는 적용일을, 절차가 진행 중인 규제에는 다음 일정을 표시합니다. 다음 일정이 정해지지 않은 규제에는 마지막으로 진행된 단계의 날짜를 표시합니다." }),
    h("div", { class: "rmap" }, [
      h("div", { class: "rmap-root" }, [
        h("div", { class: "rmap-root-text" }, [
          h("a", { class: "rmap-root-name", href: `#rules-${map.root.id}`, text: keepWhole(map.root.name) }),
          h("p", { class: "rmap-root-now" }, [h("b", { text: base.stage }), base.dates ? h("span", { text: `${day(base.dates.applies)} 적용` }) : null, base.nextDate ? h("span", { text: `${day(base.nextDate) || base.nextDate} 다음 일정` }) : null]),
          ...map.root.also.map((one) => h("a", { class: "rmap-root-also", href: `#rules-${one.id}`, text: keepWhole(one.name) })),
        ]),
      ]),
      ...map.rows.map((line, index) => row(line, byId, index)),
    ]),
  ]);
}
