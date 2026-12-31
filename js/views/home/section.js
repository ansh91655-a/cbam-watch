// 첫 화면의 단락 하나. 화면 너비를 다 쓰는 면 안에 큰 제목, 그 화면으로 가는 길, 내용을 놓는다. 면의 색은 tone(옅은 회색 grey, 남색 navy)이 정한다(home.css).
import { h, unsplit } from "../../ui/dom.js";
import { icon } from "../../ui/icons.js";

export function section(name, { id, title, href = "", more = "", tone = null }, body) {
  return h("section", { class: `hs hs-${name} bleed`, "data-tone": tone, "aria-labelledby": id }, h("div", { class: "hs-inner" }, [
    h("div", { class: "hs-head" }, [h("h2", { id }, unsplit(title)), href ? h("a", { class: "hs-more", href }, [h("span", { text: more }), icon("next", 16)]) : null]),
    ...body,
  ]));
}
