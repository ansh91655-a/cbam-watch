// 해설서 목차의 카드: 장마다 하나. 위에 그 장의 삽화(assets/art/hb-<장>.svg), 아래에 장의 번호와 제목, 한 줄 설명을 둔다.
// 다른 제도를 다루는 장(scope가 있는 장: 영국 CBAM)은 EU CBAM의 장들 아래에 한 줄을 다 써서 놓는다(data-apart).
import { art } from "../../ui/art.js";
import { h } from "../../ui/dom.js";
import { count } from "../../ui/format.js";
import { photo, photoFor } from "../../ui/photo.js";

export const chapterArt = (chapter, options) => art(`hb-${chapter.id}`, options);

function card(chapter, at) {
  return h("li", { "data-apart": chapter.scope ? "true" : null }, h("a", { class: "hb-card", href: `#handbook-${chapter.id}` }, [
    h("span", { class: "hb-card-pic", "aria-hidden": "true", "data-photo": photoFor(`hb-${chapter.id}`) ? "" : null }, [photo(`hb-${chapter.id}`, "card", { className: "hb-photo" }) || chapterArt(chapter), h("span", { class: "hb-no", text: String(at + 1) })]),
    h("span", { class: "hb-card-text" }, [
      h("h3", {}, [h("span", { class: "sr", text: `${at + 1}장 ` }), chapter.title]),
      h("p", { text: chapter.lead }),
      h("span", { class: "count", text: `절 ${count(chapter.sections.length)}개` }),
    ]),
  ]));
}

export const chapterCards = (book) => h("ol", { class: "hb-chapters" }, book.chapters.map(card));
