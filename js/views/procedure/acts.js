// 입법 절차 화면의 '법령의 종류'. 규정·지침·결정의 차이, 법률과 하위 법령(위임규정, 이행규정)의 차이, 문서 번호 읽는 법을 적는다.
import { citeFold } from "../../procedure/parts.js";
import { h, table } from "../../ui/dom.js";
import { stackable } from "../../ui/stack.js";

// 두 갈래: 형식(구속력의 범위가 다르다)과 제정 방식(누가 어떤 절차로 정하는가)
const FORMS = new Set(["regulation", "directive", "decision", "soft"]);

const block = (book, id, title, rows) => (rows.length ? h("div", { class: "stack act-group" }, [
  h("h3", { id, text: title }),
  h("dl", { class: "act-list", "data-n": rows.length }, rows.map((one) => h("div", { class: "act", id: `pr-acts-${one.key}`, tabindex: "-1" }, [
    h("dt", {}, [h("span", { text: one.name }), h("span", { class: "act-en", lang: "en", text: one.en })]),
    h("dd", {}, [h("p", { text: one.text }), citeFold(book, one.basis, one.name)]),
  ]))),
]) : null);

export function acts(book) {
  const codes = book.codes || [];
  const rows = codes.map((one) => h("tr", {}, [h("th", { scope: "row" }, h("code", { text: one.code })), h("td", {}, [h("p", { text: one.text }), citeFold(book, one.basis, one.code)])]));
  const guide = rows.length ? stackable(table(["번호 예시", "의미"], rows, "문서 번호 읽는 법"), { wideLast: true }) : null;
  return h("section", { class: "stack proc-sec", id: "pr-acts", tabindex: "-1", "aria-labelledby": "h-pr-acts" }, [
    h("div", { class: "sec-head" }, [h("h2", { id: "h-pr-acts", text: "법령의 종류" }), h("span", { class: "count", text: `${book.acts.length}가지` })]),
    h("p", { class: "sec-lead", text: "EU 법령은 형식에 따라 구속력의 범위가 다르고, 제정 기관과 절차에 따라 법률과 하위 법령으로 나뉩니다." }),
    block(book, "h-pr-forms", "형식에 따른 구분", book.acts.filter((one) => FORMS.has(one.key))),
    block(book, "h-pr-makers", "제정 방식에 따른 구분", book.acts.filter((one) => !FORMS.has(one.key))),
    guide ? h("div", { class: "stack code-guide" }, [
      h("h3", { id: "h-pr-codes", text: "문서 번호 읽는 법" }),
      guide,
    ]) : null,
  ]);
}
