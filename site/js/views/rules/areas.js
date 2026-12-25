// 규제 전체 화면의 '업무별 규정': 시행 중인 규정을 맡은 업무(glance.area)에 따라 단으로 나누어 놓는다. 단마다 업무의 이름, 그 업무의 규정과 한 줄 풀이.
import { stageOf, underName } from "../../rules/stages.js";
import { h } from "../../ui/dom.js";
import { keepWhole } from "../../ui/format.js";
import { icon } from "../../ui/icons.js";
import { gistOf, ruleName } from "./parts.js";

const ICONS = { base: "law", emissions: "emissions", verify: "verify", declare: "declare", cost: "price", fund: "sources", abroad: "abroad", dispute: "limits" };

const OTHER = { code: "other", name: "그 밖의 규정" };

// [{ code, name, rules }]: 규정이 있는 업무만. 업무가 적혀 있지 않은 규정(새로 더한 것)은 끝의 '그 밖의 규정'에 놓아 빠뜨리지 않는다
export function byArea(rules, areas) {
  const live = rules.filter((rule) => stageOf(rule) === "live" );
  const known = new Set(areas.map((area) => area.code));
  const codeOf = (rule) => (known.has((rule.glance || {}).area) ? rule.glance.area : OTHER.code);
  return [...areas, OTHER].map((area) => ({ ...area, rules: live.filter((rule) => codeOf(rule) === area.code) })).filter((area) => area.rules.length);
}

export function areaBlock(rules, areas) {
  const columns = byArea(rules, areas || []);
  if (!columns.length) return null;
  const size = columns.reduce((sum, area) => sum + area.rules.length, 0);
  return h("section", { class: "stack", "aria-labelledby": "h-areas" }, [
    h("div", { class: "sec-head" }, [h("h2", { id: "h-areas", text: "업무별 시행 규정" }), h("span", { class: "count", text: `${size}건` })]),
    h("div", { class: "areas", "data-n": columns.length }, columns.map((area) => h("section", { class: "area", "aria-labelledby": `h-area-${area.code}` }, [
      h("h3", { id: `h-area-${area.code}` }, [icon(ICONS[area.code] || "law", 20), h("span", { text: area.name }), h("span", { class: "area-n", text: area.rules.length })]),
      h("ul", {}, area.rules.map((rule) => h("li", {}, h("a", { href: `#rules-${rule.id}` }, [
        h("strong", {}, ruleName(rule)),
        gistOf(rule),
        h("span", { class: "area-doc", text: keepWhole(underName(rule)).replace(/^\S+규정 /, "") }),
      ])))),
    ]))),
  ]);
}
