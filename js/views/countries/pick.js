// 비교할 국가의 칸: 고른 나라들(누르면 뺀다)과 나라를 더하는 칸
import { HOME } from "../../countries/compare.js";
import { h } from "../../ui/dom.js";
import { icon } from "../../ui/icons.js";
import { row } from "../calc/fields.js";

// toggle(부호, 다시 그린 뒤 초점을 둘 선택자), reset: 처음 화면의 나라들로 되돌린다
export function countryFields(book, state, toggle, reset) {
  const names = new Map(book.countries.map((one) => [one.code, one.ko]));
  const rest = book.countries.filter((one) => !state.picked.includes(one.code)).sort((a, b) => a.ko.localeCompare(b.ko, "ko"));
  const select = h("select", { id: "ct-add" }, [h("option", { value: "", text: "국가 선택" }), ...rest.map((one) => h("option", { value: one.code, text: one.ko }))]);
  select.addEventListener("change", () => { if (select.value) toggle(select.value, "#ct-add"); });
  return row("비교할 국가", [
    h("ul", { class: "ct-picked" }, state.picked.map((code) => h("li", {}, code === HOME
      ? h("span", { class: "pill ct-home", text: names.get(code) })
      : h("button", { type: "button", class: "pill ct-drop", title: `${names.get(code)} 제외`, "aria-label": `${names.get(code)} 제외`, onclick: () => toggle(code, "#ct-add") }, [h("span", { text: names.get(code) }), icon("close", 12)])))),
    h("div", { class: "ct-add" }, [
      h("label", { class: "field", for: "ct-add" }, [h("span", { text: "국가 추가" }), select]),
      h("button", { type: "button", class: "btn", text: "초기화", onclick: reset }),
    ]),
  ]);
}
