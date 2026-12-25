// 입법 절차 화면의 '기관'. 기관마다 한 칸: 그림과 이름, 한 줄 정의. 하는 일과 근거, CBAM 관련 최근 활동은 접어 둔다(기관이 아홉 곳이라 모두 펼치면 화면이 아주 길어진다).
import { activity, alsoCalled } from "../../procedure/model.js";
import { cites } from "../../procedure/parts.js";
import { art } from "../../ui/art.js";
import { h } from "../../ui/dom.js";
import { day, koreanDate } from "../../ui/format.js";
import { ruleName } from "../rules/parts.js";

// 그 기관이 맡은 단계에서 일어난 일(규제의 연혁에서 고른다). 없으면 싣지 않는다.
function seen(book, rules, one) {
  const rows = activity(book, rules, one.key, 3);
  if (!rows.length) return null;
  return h("div", { class: "who-seen" }, [
    h("h4", { text: "CBAM 관련 최근 활동" }),
    h("ul", {}, rows.map(({ rule, step, event }) => h("li", {}, [
      h("time", { datetime: event.date, title: koreanDate(event.date) || null, text: day(event.date) || event.date }),
      h("p", {}, [h("span", { text: step.name }), h("a", { href: `#rules-${rule.id}` }, ruleName(rule))]),
    ]))),
  ]);
}

function row(book, rules, one) {
  return h("article", { class: "who-row", id: `pr-who-${one.key}`, tabindex: "-1" }, [
    h("header", { class: "who-head" }, [
      art(`spot-${one.key}`, { className: "who-art" }),
      h("div", {}, [
        h("h3", { text: one.name }),
        h("p", { class: "who-en", lang: "en", text: one.en }),
        one.aka ? h("p", { class: "who-en", text: alsoCalled(one.aka) }) : null,
      ]),
    ]),
    h("div", { class: "who-main" }, [
      h("p", { class: "who-role", text: one.role }),
      h("details", { class: "who-more" }, [
        h("summary", { "aria-label": `${one.name}의 역할과 최근 활동 보기`, text: "역할과 최근 활동 보기" }),
        h("ul", { class: "who-points" }, one.points.map((point) => h("li", {}, [h("p", { text: point.text }), cites(book, point.basis)]))),
        seen(book, rules, one),
      ]),
    ]),
  ]);
}

export function who(book, rules) {
  return h("section", { class: "stack proc-sec", id: "pr-who", tabindex: "-1", "aria-labelledby": "h-pr-who" }, [
    h("div", { class: "sec-head" }, [h("h2", { id: "h-pr-who", text: "기관별 역할" }), h("span", { class: "count", text: `${book.institutions.length}곳` })]),
    h("p", { class: "sec-lead", text: "입법 과정에 참여하는 기관입니다. 기관별 역할과 근거 조문, 최근 활동은 펼쳐서 확인할 수 있습니다." }),
    h("div", { class: "who-list" }, book.institutions.map((one) => row(book, rules, one))),
  ]);
}
