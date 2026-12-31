// 시트 하나의 안내: 하는 일, 설명 그림, 입력 항목의 표, 양식에 수록된 예시, 준비할 자료, 유의 사항, 앞뒤 시트로 가는 길.
import { figureNode } from "../../figure/figure.js";
import { NEED } from "../../report/labels.js";
import { around, hrefOf } from "../../report/place.js";
import { h, table } from "../../ui/dom.js";
import { icon } from "../../ui/icons.js";
import { stackable } from "../../ui/stack.js";
import { basis, letter, RULE } from "./marks.js";

// 표의 한 줄: 칸(구분에 맞춘 색), 국문 이름과 양식에 적힌 영문 이름, 입력할 내용, 단위
function row(one) {
  return h("tr", { "data-need": one.need }, [
    h("td", { class: "rep-where" }, [h("span", { class: "rep-cells" }, one.cell.split(/,\s*/).map((cell) => h("span", { class: "rep-cell", "data-tone": one.need, text: cell }))), h("span", { class: "rep-need", text: NEED[one.need] })]),
    h("td", { class: "rep-what" }, [h("strong", { text: one.ko }), one.en && one.en.length ? h("small", { lang: "en", text: one.en.join(" / ") }) : null]),
    h("td", { class: "rep-how" }, [h("span", { text: one.text }), basis(one)]),
    h("td", { class: "rep-unit", text: one.unit || "" }),
  ]);
}

function block(one, at) {
  return h("section", { class: "stack rep-block", "aria-labelledby": `h-rep-block-${at}` }, [
    h("h3", { id: `h-rep-block-${at}`, text: one.title }),
    one.text ? h("p", { class: "rep-block-text", text: one.text }) : null,
    stackable(table(["칸과 구분", "항목", "입력 내용", "단위·형식"], one.rows.map(row), one.title)),
  ]);
}

function examples(one) {
  if (!one) return null;
  return h("section", { class: "stack rep-examples", "aria-labelledby": "h-rep-examples" }, [
    h("h3", { id: "h-rep-examples", text: one.title }),
    stackable(table(["방법", "배출원", "입력값", { text: "계산 결과", num: true }], one.rows.map((row) => h("tr", {}, [
      h("td", { text: row.name }), h("td", { text: row.what }), h("td", { text: row.input }), h("td", { class: "num", text: row.result }),
    ])), one.title)),
  ]);
}

export function prepareList(rows, id) {
  if (!rows || !rows.length) return null;
  return h("section", { class: "rep-prepare", "aria-labelledby": id }, [
    h("h3", { id }, [icon("checklist", 18), h("span", { text: "준비할 자료" })]),
    h("ul", {}, rows.map((text) => h("li", { text }))),
    h("p", {}, h("a", { href: hrefOf("check"), text: "자료 점검표 열기" })),
  ]);
}

export function noteList(rows, id) {
  if (!rows || !rows.length) return null;
  return h("section", { class: "stack", "aria-labelledby": id }, [
    h("h3", { id, text: "유의 사항" }),
    h("dl", { class: "rep-notes" }, rows.map((one) => h("div", {}, [h("dt", { text: one.title }), h("dd", {}, [h("p", { text: one.text }), basis(one)])]))),
  ]);
}

export function pager(sheets, result, id) {
  const { prev, next } = around(sheets, result, id);
  const link = (one, way) => (one ? h("a", { class: "hb-turn", "data-way": way, href: one.href }, [
    h("small", { text: way === "prev" ? "이전" : "다음" }),
    h("b", { text: one.mark ? `${one.mark}. ${one.name}` : one.name }),
  ]) : h("span"));
  return h("nav", { class: "hb-pager", "aria-label": "이전 시트와 다음 시트" }, [link(prev, "prev"), link(next, "next")]);
}

export function sheetHead(mark, title, code, lead) {
  return h("div", { class: "rep-head" }, [
    mark,
    h("div", {}, [h("h2", { text: title }), h("p", { class: "count" }, [h("span", { text: "시트 이름 " }), h("span", { lang: "en", text: code })])]),
    h("div", { class: "rep-lead" }, [h("p", { text: lead.text }), basis(lead)]),
  ]);
}

export function sheetPage(sheet, sheets, result) {
  return [
    sheetHead(letter(sheet.id), sheet.title, sheet.sheet, sheet.lead),
    sheet.figure ? figureNode(sheet.figure, `rep-${sheet.id}`) : null,
    ...sheet.blocks.map(block),
    examples(sheet.examples),
    prepareList(sheet.prepare, "h-rep-prepare"),
    noteList(sheet.notes, "h-rep-notes"),
    h("p", { class: "prep-note", text: RULE }),
    pager(sheets, result, sheet.id),
  ];
}
