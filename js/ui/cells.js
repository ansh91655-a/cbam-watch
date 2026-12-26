// 표의 칸을 내용에 맞게 놓는다: 수는 오른쪽 끝을 맞추고, 비율은 막대를 곁들이고, 날짜와 번호는 두 줄로 갈라지지 않게 한다.
// 글로만 적힌 표(해설서의 표)는 열마다 무엇이 들었는지 여기에서 가려낸다. 꾸밈은 css/table.css에 있다.
import { h } from "./dom.js";
import { keepWhole } from "./format.js";

const NUMBER = /^[−-]?[\d,]+(?:\.\d+)?(?:%|톤)?$/;
const PERCENT = /^[\d.]+%$/;
const LINE = 14;    // 이보다 짧은 글만 든 열은 줄을 바꾸지 않는다(날짜 "2026년 12월 14일"까지)
const SHORT = 26;   // 칸의 글이 모두 이보다 짧은 표는 화면 너비를 다 쓰지 않는다

// 번호가 든 괄호 하나("(SI 2026/802)")는 한 덩어리로 두고, 이름과 붙어 있으면 그 앞에서 줄을 바꿀 수 있게 한다.
// 글자는 더하지 않는다(찾기와 복사가 자료의 글 그대로 되게). 요소의 자식을 돌려준다.
const whole = (text) => keepWhole(text).replace(/\(SI (?=\d)/g, "(SI\u00a0").split(/(?<=[가-힣])(?=\(SI\u00a0)/)
  .flatMap((part, at) => (at ? [h("wbr"), part] : [part]));

// 열마다의 꼴: "share"(비율만 든 열 하나뿐인 표), "num"(수), "line"(날짜처럼 모두 짧은 글이라 줄을 바꾸지 않는 열), "text"
export function columns(head, rows) {
  return head.map((_, at) => {
    if (at === 0) return "text";
    const cells = rows.map((row) => String(row[at] || ""));
    const numbers = cells.filter((cell) => NUMBER.test(cell));
    if (numbers.length < 2 || numbers.length < cells.length - 1) return cells.every((one) => one.length <= LINE) ? "line" : "text";
    return head.length === 2 && numbers.every((cell) => PERCENT.test(cell)) ? "share" : "num";
  });
}

export const fits = (head, rows) => head.length <= 4 && [head, ...rows].every((row) => row.every((cell) => String(cell).length <= SHORT));

export function cell(text, kind) {
  if (kind === "share" && PERCENT.test(text)) {
    return h("td", { class: "cell-share" }, [h("b", { text }), h("span", { class: "cell-bar", "aria-hidden": "true", style: `--share:${(parseFloat(text) / 100).toFixed(4)}` })]);
  }
  return h("td", { class: kind === "num" && NUMBER.test(text) ? "num" : kind === "line" ? "cell-line" : null }, whole(text));
}

export const rowName = (text) => h("th", { scope: "row" }, whole(text));

// 오르내림: 방향을 세모로도 알린다(색만으로 뜻을 나누지 않는다)
export const delta = (value, text) => h("span", { class: "cell-delta", "data-dir": value > 0 ? "up" : value < 0 ? "down" : null, text });
