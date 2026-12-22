// 첫 화면 판의 머리: 아이콘과 제목, 오른쪽에 그 화면으로 가는 길.
import { h } from "../../ui/dom.js";
import { icon } from "../../ui/icons.js";

export function panelHead(id, name, title, href, more) {
  return h("div", { class: "panel-head" }, [h("h2", { id }, [icon(name), h("span", { text: title })]), h("a", { class: "more", href, text: more })]);
}
