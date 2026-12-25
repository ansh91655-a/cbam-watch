// 규제 목록의 한 묶음: 제목과 건수, 그 묶음의 규제(entry.js). 아직 움직이는 규제를 앞에, 시행 중이거나 종료된 규제를 뒤에 놓는다.
import { stageOf } from "../../rules/stages.js";
import { h } from "../../ui/dom.js";
import { entries } from "./entry.js";

const ORDER = ["progress", "adopted", "dispute", "live", "ended"];

export const inOrder = (rules) => ORDER.flatMap((stage) => rules.filter((rule) => stageOf(rule) === stage));

export function groupSection(group, rules) {
  return h("section", { class: "stack", "aria-labelledby": `h-g-${group.code}` }, [
    h("div", { class: "sec-head" }, [h("h2", { id: `h-g-${group.code}`, text: group.name }), h("span", { class: "count", text: `${rules.length}건` })]),
    entries(inOrder(rules)),
  ]);
}
