// 배출량 보고서 안내의 여러 화면이 함께 쓰는 작은 조각: 근거의 줄, 시트의 글자표, 시트로 가는 링크, 절의 머리.
import { SOURCE } from "../../report/labels.js";
import { hrefOf } from "../../report/place.js";
import { lawHref } from "../../laws/refs.js";
import { h } from "../../ui/dom.js";
import { icon } from "../../ui/icons.js";

// 근거: 공식 양식에만 적힌 것이면 표시하지 않는다(화면 아래에 한 번 밝힌다). 사용 설명서나 법령이 근거이면 그 이름을 적고, 법령은 그 조문으로 잇는다
export function basis(one) {
  const by = (one.by || []).filter((name) => name !== "template").map((name) => SOURCE[name]);
  const refs = one.refs || [];
  if (!by.length && !refs.length) return null;
  return h("p", { class: "ref-links rep-basis" }, [
    h("span", { class: "ref-name" }, [icon("law", 13), h("span", { text: "근거" })]),
    h("span", { class: "ref-list" }, [...by.map((name) => h("span", { text: name })), ...refs.map((ref) => h("a", { href: lawHref(ref), text: ref.label }))]),
  ]);
}

export const RULE = "근거를 따로 표시하지 않은 내용은 공식 양식의 안내를 따른 것입니다.";

export const letter = (id) => h("span", { class: "rep-letter", "aria-hidden": "true", text: id.toUpperCase() });

// 시트로 가는 짧은 링크들: "B 시트", "요약본"
export function sheetLinks(ids, name = "관련 시트") {
  if (!ids || !ids.length) return null;
  return h("p", { class: "rep-to" }, [h("span", { text: name }),
    ...ids.map((id) => h("a", { href: hrefOf(id), text: id === "result" ? "요약본" : `${id.toUpperCase()} 시트` }))]);
}

export function head(id, title, extra) {
  return h("div", { class: "sec-head" }, [h("h2", { id, text: title }), extra || null]);
}
