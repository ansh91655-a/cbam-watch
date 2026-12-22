// 요약본과 도구 시트: 직접 입력하지 않는 시트마다 무엇이 담기는지.
import { h } from "../../ui/dom.js";
import { icon } from "../../ui/icons.js";
import { basis, RULE } from "./marks.js";
import { noteList, pager, sheetHead } from "./sheet.js";

export function resultPage(sheets, result) {
  return [
    sheetHead(h("span", { class: "rep-letter", "aria-hidden": "true" }, icon("file", 20)), result.title, "Summary_1~4, CP_Interface, L_Tools, M_FurtherGuidance", result.lead),
    h("ul", { class: "rep-results" }, result.sheets.map((one) => h("li", {}, [
      h("p", { class: "rep-code", lang: "en", text: one.sheet }),
      h("h3", { text: one.title }),
      h("p", { text: one.text }),
      basis(one),
    ]))),
    noteList(result.notes, "h-rep-notes"),
    h("p", { class: "prep-note", text: RULE }),
    pager(sheets, result, "result"),
  ];
}
