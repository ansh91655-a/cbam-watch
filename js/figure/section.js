// 다른 메뉴에 놓는 그림 한 덩이: 제목, 한 줄 설명, 해설서의 그림(figure/book.js), 그 그림을 설명한 해설서의 절로 가는 링크.
import { h } from "../ui/dom.js";
import { bookFigure } from "./book.js";

// id: 제목의 이름표, ref: 해설서의 "장.절"
export function figureSection(id, title, ref, { lead = "", more = "해설서에서 자세히 보기" } = {}) {
  return h("section", { class: "stack fig-sec", "aria-labelledby": id }, [
    h("div", { class: "sec-head" }, [h("h2", { id, text: title }), h("a", { href: `#handbook-${ref}`, text: more })]),
    lead ? h("p", { class: "sec-lead", text: lead }) : null,
    bookFigure(ref, { wide: true }),
  ]);
}
