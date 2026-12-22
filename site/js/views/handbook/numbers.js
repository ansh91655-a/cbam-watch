// 숫자로 보는 CBAM: 해설서에 나오는 주요 수(book.numbers)를 크게 놓는다. 누르면 그 수를 설명한 절로 간다.
// 값이 그 절의 글에 있는지는 tools/publish/handbook.py가 검사한다.
import { art } from "../../ui/art.js";
import { h } from "../../ui/dom.js";

export function bigNumbers(book) {
  const rows = book.numbers || [];
  if (!rows.length) return null;
  return h("section", { class: "stack", "aria-labelledby": "h-hb-numbers" }, [
    h("h2", { id: "h-hb-numbers", text: "숫자로 보는 CBAM" }),
    h("ul", { class: "hb-numbers" }, rows.map((row) => h("li", {}, h("a", { class: "hb-number", href: row.href }, [
      art(row.art, { className: "hb-number-art" }),
      h("strong", { text: row.value }),
      h("span", { text: row.label }),
    ])))),
  ]);
}
