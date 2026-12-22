// 부문별 정보의 '생산공정과 전구물질': 공정도 하나와, 공정마다 무엇을 산정에 넣는지의 표, 근거.
// 자료는 data/routes.json(tools/publish/routes.py)이고, 그림은 js/figure가 그린다.
import { figureNode } from "../../figure/figure.js";
import { lawHref } from "../../laws/refs.js";
import { h, table } from "../../ui/dom.js";
import { keepWhole } from "../../ui/format.js";
import { icon } from "../../ui/icons.js";
import { stackable } from "../../ui/stack.js";

const NONE = "–";

// 어느 줄에도 값이 없는 칸(생산경로)은 표에서 뺀다
const COLUMNS = [["품목군", "name"], ["CN 코드", "cn"], ["생산경로", "route"], ["전구물질", "from"], ["직접배출량에 포함", "count"]];

const cell = (step, key) => h("td", { "data-col": key, "data-none": step[key] ? null : "" }, [h("span", { text: keepWhole(step[key]) || NONE }), key === "count" && step.out ? h("span", { class: "route-out", text: `제외: ${step.out}` }) : null]);

function steps(route, name) {
  const columns = COLUMNS.filter(([, key]) => route.steps.some((step) => step[key]));
  return stackable(table(columns.map(([text]) => text), route.steps.map((step) => h("tr", {}, columns.map(([, key], at) =>
    (at === 0 ? h("th", { scope: "row", text: step[key] }) : cell(step, key))))), `${name} 부문의 공정별 산정 범위`));
}

const basis = (refs) => (refs.length ? h("p", { class: "ref-links" }, [h("span", { class: "ref-name" }, [icon("law", 14), h("span", { text: "근거" })]), ...refs.map((ref) => h("a", { href: lawHref(ref), text: ref.label }))]) : null);

export function routesSection(sector, route) {
  if (!route) return null;
  const refs = [...(route.commonBasis || []), ...(route.basis || [])];
  const seen = new Set();
  return h("section", { class: "panel route", "aria-labelledby": "h-sector-routes" }, [
    h("h2", { id: "h-sector-routes", text: "생산공정과 전구물질" }),
    h("p", { class: "route-lead", text: route.lead }),
    figureNode(route.figure, "route-fig"),
    h("h3", { text: "공정별 산정 범위" }),
    steps(route, sector.name),
    h("ul", { class: "route-notes" }, [route.note, ...(route.common || [])].filter(Boolean).map((text) => h("li", { text }))),
    // 같은 조문을 두 번 잇지 않는다(부문의 근거와 공통 근거가 같은 부속서를 가리킨다)
    basis(refs.filter((ref) => { const key = `${ref.act}.${ref.part}`; if (seen.has(key)) return false; seen.add(key); return true; })),
    h("p", { class: "route-more" }, h("a", { class: "btn", href: "#handbook-embedded.framework" }, [icon("law", 15), h("span", { text: "해설서에서 시스템 경계 알아보기" })])),
  ]);
}
