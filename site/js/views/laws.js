// 규정 원문의 첫 화면. 전체 규정과 안내 문서(가이던스, 등록부 안내서, 보고서)에서 낱말이나 질문으로 조문을 찾고, 문서를 골라 원문과 국문 번역을 나란히 보는 화면(#law-…)으로 간다.
// 문서는 갈래마다 어떻게 이루어졌는지를 그림으로 먼저 보이고, 원문의 이름과 링크를 적은 목록은 접어 둔다(laws/documents.js).
// #laws-<찾을 말>로 오면 그 말로 찾은 결과를 보여 준다(결과를 주소로 남겨 뒤로 가기와 공유가 되게 한다. laws/results.js).
import * as data from "../data.js";
import { band } from "../ui/band.js";
import { fill, h } from "../ui/dom.js";
import { count } from "../ui/format.js";
import { icon } from "../ui/icons.js";
import { groupTabs } from "../ui/tabs.js";
import { unloaded } from "../ui/unloaded.js";
import { group, GROUPS, membersOf } from "./laws/documents.js";
import { results } from "./laws/results.js";

const EXAMPLES = ["인증서는 언제까지 제출하나요", "내재배출량 검증", "기본값", "소량 면제", "제3국에서 지불한 탄소가격", "벌칙", "default values"];

// 갈래로 바로 내려가는 단추
function jumps(acts) {
  return h("nav", { class: "law-jumps", "aria-label": "문서 종류" }, GROUPS.filter(({ key }) => membersOf(acts, key).length).map(({ key, name }) =>
    h("button", { type: "button", class: "law-jump", onclick: () => document.getElementById(`laws-${key}`).scrollIntoView({ block: "start" }) },
      [h("span", { text: name }), h("b", { text: count(membersOf(acts, key).length) })])));
}

export async function render(main, arg) {
  const [acts, pdfs, maps] = await Promise.all([data.laws(), data.pdfs(), data.lawMaps(), data.figures()]);
  let query = "";
  try { query = decodeURIComponent(arg || ""); } catch (error) { query = arg || ""; }
  const input = h("input", { id: "law-q", type: "search", value: query, placeholder: "예: 인증서는 언제까지 제출하나요", autocomplete: "off" });
  const go = (text) => { location.hash = text.trim() ? `#laws-${encodeURIComponent(text.trim())}` : "#laws"; };
  const holder = h("div", { class: "stack", hidden: !query });  // 찾은 결과가 들어갈 자리
  fill(main,
    band("규정 원문", "CBAM 규정과 이행·위임규정, EU 집행위원회의 가이던스와 등록부 안내서를 국문 번역과 함께 제공합니다. 검색어나 질문으로 조문을 찾을 수 있습니다.", groupTabs("laws"), "laws"),
    acts.length ? null : unloaded("규정 원문의 목록을"),
    h("form", { class: "law-search", role: "search", onsubmit: (event) => { event.preventDefault(); go(input.value); } }, [
      h("label", { class: "sr", for: "law-q", text: "전체 규정 검색" }), icon("search", 20), input, h("button", { class: "btn btn-main", type: "submit", text: "검색" })]),
    h("p", { class: "find-examples" }, EXAMPLES.map((text) => h("button", { type: "button", class: "chip", text, onclick: () => go(text) }))),
    holder,
    acts.length ? jumps(acts) : null,
    ...GROUPS.map((entry) => group(entry, acts, pdfs, maps)),
  );
  if (query) await results(holder, query);
  return query ? `‘${query}’ 검색` : "";
}
