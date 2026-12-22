// 근거 줄: 사이트의 규정 원문에 있는 조문이면 그 조문으로, 없으면 원문이 있는 바깥 주소로 잇는다. 띠의 설명과 날짜별 목록이 함께 쓴다.
import { h, safeLink } from "../../ui/dom.js";
import { icon } from "../../ui/icons.js";
import { lawRefs } from "../../ui/lawrefs.js";
import { outMark } from "../../ui/outmark.js";

// one: { basis, link }, refs: [{ act, part, label }], name: 줄 머리의 말, sign: 바깥 주소일 때의 아이콘
export function basisLine(one, refs, name = "근거 조문", sign = "law") {
  if (refs && refs.length) return lawRefs(refs, name);
  const link = safeLink(one.link, one.basis);
  if (link) link.append(outMark());
  return one.basis ? h("p", { class: "ref-links" }, [h("span", { class: "ref-name" }, [icon(sign, 14), h("span", { text: name })]), h("span", { class: "ref-list" }, link || h("span", { text: one.basis }))]) : null;
}
