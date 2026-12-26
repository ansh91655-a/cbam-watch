// 고르는 칸: 이름표와 <select>. 맨 위에 '전체'(빈 값)를 둔다. options는 글이거나 { value, text }이다.
import { h } from "./dom.js";

export function select(id, label, options, onChange, value = "") {
  const box = h("select", { id, onchange: onChange }, [h("option", { value: "", text: "전체" }), ...options.map((option) =>
    h("option", { value: option.value ?? option, text: option.text ?? option }))]);
  box.value = value;
  return h("label", { class: "field", for: id }, [h("span", { text: label }), box]);
}
