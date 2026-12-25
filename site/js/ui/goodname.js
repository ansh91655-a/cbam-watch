// 품목의 이름: 국문 참고 번역(tools/cn/korean.py가 붙인 ko)을 먼저, 법령의 영문 표기를 그 아래에 작게 적는다. 국문이 없는 품목은 영문만 적는다.
import { h } from "./dom.js";

// one: { ko, text, remark(영문 표기가 품목분류표와 다른 품목에만 있는 풀이) }. tag와 kind는 감싸는 요소의 이름과 class
export function goodName(one, tag = "span", kind = "") {
  const named = ["good-name", kind].filter(Boolean).join(" ");
  if (!one.ko) return h(tag, { class: named, lang: "en", text: one.text });
  return h(tag, { class: named }, [h("span", { class: "good-ko", text: one.ko }), one.text ? h("small", { lang: "en", text: one.text }) : null, one.remark ? h("small", { class: "good-remark", text: one.remark }) : null]);
}

// 한 줄로만 적을 자리(표의 칸 등): 국문 이름을 적고 영문은 가리킬 때 보인다
export function shortName(one, tag = "span", kind = "") {
  return one.ko ? h(tag, { class: kind || null, title: one.text, text: one.ko }) : h(tag, { class: kind || null, lang: "en", title: one.text, text: one.text });
}
