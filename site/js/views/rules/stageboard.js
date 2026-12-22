// 규제 전체 화면의 '단계별 현황': 규제를 현재 단계로 나누어 한 화면에 보여 준다. 나누는 기준은 rules/stages.js에 있다.
// 좁은 화면에서는 단계마다 접었다 펴는 칸이 되고, 채택 전과 시행 대기만 펼쳐 둔다(시행 중인 규제가 많아 모두 펼치면 화면이 아주 길어진다).
import { byStage, underName } from "../../rules/stages.js";
import { art } from "../../ui/art.js";
import { h, unsplit } from "../../ui/dom.js";

const WIDE = "(min-width: 760px)";
const OPEN = new Set(["progress", "adopted"]);

function list(stage) {
  return h("ul", { class: "stage-list" }, stage.rules.map((rule) => h("li", {}, h("a", { href: `#rules-${rule.id}` }, [
    h("strong", {}, unsplit(rule.name)),
    h("span", { text: underName(rule) }),
  ]))));
}

function box(stage, wide) {
  const head = [
    art(stage.art, { className: "stage-art" }),
    h("div", {}, [h("h3", { text: stage.name }), h("p", { text: stage.about })]),
    h("span", { class: "stage-count" }, [h("b", { text: stage.rules.length }), "건"]),
  ];
  return wide
    ? h("section", { class: "stage-box", "data-tone": stage.key }, [h("div", { class: "stage-head" }, head), list(stage)])
    : h("details", { class: "stage-box", "data-tone": stage.key, open: OPEN.has(stage.key) }, [h("summary", { class: "stage-head" }, head), list(stage)]);
}

export function stageBoard(rules) {
  const stages = byStage(rules);
  if (!stages.length) return null;
  const wide = window.matchMedia(WIDE).matches;
  return h("section", { class: "stack", "aria-labelledby": "h-stages" }, [
    h("div", { class: "sec-head" }, [h("h2", { id: "h-stages", text: "단계별 현황" }), h("span", { class: "count", text: `${rules.length}건` })]),
    h("p", { class: "sec-lead", text: "규제를 현재 단계에 따라 나누었습니다. 규제명을 선택하면 연혁과 원문을 확인할 수 있습니다." }),
    h("div", { class: "stages" }, stages.map((stage) => box(stage, wide))),
  ]);
}
