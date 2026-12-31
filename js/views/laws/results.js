// 규정 원문에서 찾은 결과: 법령의 조문을 먼저, 이어서 가이던스와 안내 자료를 관련도순으로 보인다.
import { find, marks, parse } from "../../laws/engine.js";
import { empty, h } from "../../ui/dom.js";
import { icon } from "../../ui/icons.js";
import { corpus, guideCorpus, hitLink, understood } from "../../ui/lawfind.js";

const LIMIT = 30;
const GUIDE_LIMIT = 15;

function hitList(title, hits, limit, names, needles) {
  return [
    h("div", { class: "sec-head" }, [h("h2", { text: title }), h("span", { class: "count", text: `${hits.length}건${hits.length === limit ? "(상위 결과)" : ""}, 관련도순` })]),
    h("ol", { class: "find-list find-wide" }, hits.map((hit) => h("li", {}, hitLink(hit, names, needles)))),
  ];
}

export async function results(holder, query) {
  holder.replaceChildren(h("p", { class: "count", text: "규정을 검색하고 있습니다." }));
  const { rows, index, names } = await corpus();
  const parsed = parse(query, index);
  if (!parsed.groups.length || !rows.length) {
    holder.replaceChildren(empty(rows.length ? "관련 조문을 찾지 못했습니다. 다른 검색어로 다시 시도해 주세요." : "규정 본문을 불러오지 못했습니다. 잠시 후 다시 시도해 주세요."));
    return;
  }
  const needles = marks(parsed);
  const hits = find(rows, parsed, { limit: LIMIT });
  const more = h("div", { class: "stack" }, h("p", { class: "count", text: "가이던스와 안내 자료를 검색하고 있습니다." }));
  const jump = h("p", { class: "find-jump" });  // 법령의 결과가 길 때 안내 문서의 결과로 바로 내려가는 링크가 들어간다
  holder.replaceChildren(
    understood(parsed),
    jump,
    ...(hits.length ? hitList("관련 조문", hits, LIMIT, names, needles) : [h("p", { class: "find-none", text: "법령에서는 관련 조문을 찾지 못했습니다." })]),
    more,
    h("p", { class: "find-note", text: "용어집에 있는 용어는 영문 표기로도 함께 검색합니다. 번역되지 않은 부분은 원문으로 표시합니다." }),
  );
  const guides = await guideCorpus();  // 안내 문서의 글은 크므로 법령의 결과를 먼저 보여 주고 나서 읽는다
  const found = find(guides.rows, parsed, { limit: GUIDE_LIMIT });
  if (!hits.length && !found.length) {
    holder.replaceChildren(empty("관련 내용을 찾지 못했습니다. 다른 검색어로 다시 시도해 주세요."));
    return;
  }
  more.replaceChildren(...(found.length ? hitList("가이던스와 안내 자료 검색 결과", found, GUIDE_LIMIT, names, needles) : []));
  if (found.length && hits.length > 3) {
    jump.replaceChildren(h("button", { type: "button", class: "chip", onclick: () => more.scrollIntoView({ block: "start" }) },
      [h("span", { text: `가이던스와 안내 자료 검색 결과 ${found.length}건 보기` }), icon("next", 14)]));
  }
}
