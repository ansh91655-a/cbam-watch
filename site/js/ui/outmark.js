// 새 창에서 열리는 글 링크의 끝에 붙이는 화살표.
// 줄이 넘어갈 때 화살표만 다음 줄에 홀로 남지 않도록, 줄이 나뉘지 않게 하는 글자(U+2060)와 묶어 앞 글자에 붙여 둔다.
import { h } from "./dom.js";
import { icon } from "./icons.js";

export function outMark(size = 13) {
  return h("span", { class: "nb out-mark" }, ["\u2060", icon("out", size)]);
}
