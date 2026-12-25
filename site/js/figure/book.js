// 해설서에 실은 그림을 다른 메뉴에서도 쓴다: 그림의 자료는 해설서의 절에 하나만 두고, 여기에서 "장.절"로 불러 온다(그림만 모은 data/figures.json).
// 부르는 화면은 본문을 그리기 전에 data.figures()를 먼저 기다린다. 그러면 그림이 본문과 함께 놓여, 뒤늦게 끼어들어 아래 글을 밀어내지 않는다.
// 그래서 해설서의 그림을 고치면 다른 메뉴의 그림도 함께 바뀐다. 부르는 이름이 해설서에 있는지는 tests/test_figures.py가 본다.
import * as data from "../data.js";
import { h } from "../ui/dom.js";
import { figureNode } from "./figure.js";

let last = 0;

// ref: "overview.flow"처럼 장과 절. wide: 글 옆이 아니라 화면 너비로 놓는 자리. more: 그림 아래에 해설서로 가는 링크를 단다
export function bookFigure(ref, { wide = false, more = "" } = {}) {
  const holder = h("div", { class: "book-fig", "data-wide": wide ? "" : null });
  const name = `book-fig-${last += 1}`;
  data.figures().then((figures) => {
    const node = figures[ref] && figureNode(figures[ref], name);
    if (!node) return;
    holder.append(node);
    if (more) holder.append(h("p", { class: "book-fig-more" }, h("a", { href: `#handbook-${ref}`, text: more })));
  }).catch(() => {});   // 그림이 없어도 그 메뉴의 글은 그대로 읽을 수 있다
  return holder;
}
