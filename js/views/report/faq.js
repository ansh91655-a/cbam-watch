// 자주 묻는 질문. 주소에 질문이 적혀 있으면(#report-faq.bubble) 그 질문으로 옮겨 간다.
import { h } from "../../ui/dom.js";
import { basis, head, RULE, sheetLinks } from "./marks.js";

export function faqPage(rows) {
  return [
    h("section", { class: "stack", "aria-labelledby": "h-rep-faq" }, [head("h-rep-faq", "자주 묻는 질문"), h("ol", { class: "rep-faq" }, rows.map((row) => h("li", { id: `faq-${row.id}`, tabindex: "-1" }, [
      h("h3", { text: row.q }),
      ...row.a.map((one) => h("div", { class: "rep-answer" }, [h("p", { text: one.text }), basis(one)])),
      sheetLinks(row.sheets),
    ])))]),
    h("p", { class: "prep-note", text: RULE }),
  ];
}

export function reach(id) {
  const node = document.getElementById(`faq-${id}`);
  if (!node) return;
  node.scrollIntoView({ block: "center" });
  node.focus({ preventScroll: true });
}
