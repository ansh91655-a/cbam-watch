// 조각이나 문서에 이어진 것(접어 둔다): 이 조를 풀어 쓴 해설서의 절, 이 조가 근거인 의무 일정, 이 조를 적은 소식, 이 조에서 나온 용어.
// 글에 법령과 조문이 또렷이 적힌 것만 이어져 있다(laws/refs.js).
import { dutyHref, tally, termHref } from "../../laws/refs.js";
import { h, safeLink } from "../../ui/dom.js";
import { count, day } from "../../ui/format.js";
import { outMark } from "../../ui/outmark.js";

const NAMES = { article: "이 조문의 관련 자료", annex: "이 부속서의 관련 자료" };

function itemLink(item) {
  if (!item.link) return h("a", { href: `#item-${item.id}`, text: item.title });
  const link = safeLink(item.link, item.title);   // 제목만 실은 소식은 원문으로 바로 간다
  if (link) link.append(outMark());
  return link || h("span", { text: item.title });
}

const dated = (date, link) => h("li", {}, [h("time", { datetime: date, text: day(date) }), link]);

export const linkedName = (part) => NAMES[part.kind] || "이 부분의 관련 자료";

// row가 없으면 null
export function linkedBlock(row, name) {
  if (!row) return null;
  return h("details", { class: "law-linked" }, [
    h("summary", {}, [h("span", { text: name }), h("span", { class: "count", text: tally(row) })]),
    row.handbook.length ? h("div", { class: "law-linked-row" }, [h("b", { text: "해설서" }),
      h("ul", {}, row.handbook.map((one) => h("li", {}, [h("span", { class: "count", text: one.chapter }), h("a", { href: one.href, text: one.title })])))]) : null,
    row.duties.length ? h("div", { class: "law-linked-row" }, [h("b", { text: "의무 일정" }),
      h("ul", {}, row.duties.map((duty) => dated(duty.date, h("a", { href: dutyHref(duty), text: duty.title }))))]) : null,
    row.items.length ? h("div", { class: "law-linked-row" }, [h("b", { text: "소식" }),
      h("ul", {}, [...row.items.map((item) => dated(item.date, itemLink(item))), row.more ? h("li", { class: "count", text: `이 밖에 ${count(row.more)}건이 더 있습니다.` }) : null])]) : null,
    row.terms.length ? h("div", { class: "law-linked-row" }, [h("b", { text: "용어" }),
      h("p", { class: "law-linked-terms" }, row.terms.map((term) => h("a", { href: termHref(term), text: term.ko || term.en })))]) : null,
  ]);
}
