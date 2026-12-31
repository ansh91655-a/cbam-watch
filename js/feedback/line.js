// 화면의 끝(바닥글 바로 위)에 놓는 한 줄: 잘못된 내용을 알리는 길. 내용을 싣는 화면에서만 보인다.
import { h } from "../ui/dom.js";
import { icon } from "../ui/icons.js";
import { tells } from "./origin.js";

const WIDE = new Set(["pdf"]);  // 화면을 다 쓰는 보기(PDF 나란히 보기)에는 놓지 않는다

export function reportLine(main) {
  const link = h("a", { class: "btn btn-small", href: "#feedback-error" }, [icon("mail", 15), h("span", { text: "의견 보내기" })]);
  const line = h("aside", { class: "report-line", "aria-label": "오류 알리기", hidden: true }, [h("p", { text: "잘못된 내용이나 빠진 자료를 발견하면 알려 주세요." }), link]);
  main.after(line);
  return (view) => { line.hidden = !tells(view) || WIDE.has(view); };
}
