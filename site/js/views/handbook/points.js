// 핵심 정리: 장의 맨 앞에 그 장의 요점(chapter.points)을 서너 줄로 보인다. 줄마다 그 내용을 다룬 절로 이어진다.
// 글의 수가 그 절에 있는지는 tools/publish/handbook.py가 검사한다.
import { h } from "../../ui/dom.js";
import { chapterArt } from "./cards.js";

// go(event, sectionId, href): 절로 옮겨 가는 일. whole이 참이면 해설서 전체를 한 화면에 놓는 자리다(인쇄에 쓰므로 삽화를 함께 놓는다).
export function keyPoints(chapter, go, whole = false) {
  const points = chapter.points || [];
  if (!points.length) return null;
  const id = `h-hb-points-${chapter.id}`;
  return h("section", { class: "hb-points", "aria-labelledby": id, "data-whole": whole ? "" : null }, [
    chapterArt(chapter, { eager: whole, className: "hb-points-art" }),
    h(whole ? "h3" : "h2", { id, text: "핵심 정리" }),
    h("ul", {}, points.map((point) => {
      const href = `#handbook-${chapter.id}.${point.section}`;
      return h("li", {}, h("a", { href, onclick: (event) => go(event, point.section, href), text: point.text }));
    })),
  ]);
}
