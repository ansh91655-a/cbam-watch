// 첫 화면의 '규제 진행 상황': 아직 끝나지 않은 규제를, 다음 일정이 가까운 것부터 그다음은 최근에 달라진 것부터 몇 건 놓는다(rules/latest.js).
import { byInterest, latest } from "../../rules/latest.js";
import { h, unsplit } from "../../ui/dom.js";
import { koreanDate, today } from "../../ui/format.js";
import { panelHead } from "./panelhead.js";

const ROWS = 5;
const OPEN_TONES = ["progress", "planned", "dispute"];

function row(rule, now) {
  const last = latest(rule, now);
  return h("li", { "data-tone": rule.tone }, [
    h("div", { class: "rr-name" }, [h("a", { href: `#rules-${rule.id}` }, unsplit(rule.name)), h("span", { class: "stage-chip", "data-tone": rule.tone, text: rule.stage })]),
    last ? h("div", { class: "rr-last" }, [
      h("p", { class: "rr-when" }, [h("b", { text: last.label }), h("time", { datetime: last.date, text: koreanDate(last.date) })]),
      h("p", { class: "rr-text", text: last.text }),
    ]) : null,
  ]);
}

export function rulesPanel(body) {
  const all = body.regulations || [];
  const now = today();
  const open = byInterest(all.filter((rule) => OPEN_TONES.includes(rule.tone)), now).slice(0, ROWS);
  if (!open.length) return null;
  return h("section", { class: "panel", "aria-labelledby": "h-rules" }, [
    panelHead("h-rules", "legis", "규제 진행 상황", "#rules", `규제 ${all.length}건 모두 보기`),
    h("ul", { class: "rule-rows" }, open.map((rule) => row(rule, now))),
  ]);
}
