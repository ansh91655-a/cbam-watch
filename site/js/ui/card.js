// 소식 한 건의 줄과 그 줄을 모은 판. 어느 화면에서나 같은 짜임으로 쓴다: 왼쪽에 날짜와 종류, 가운데에 제목, 출처, 요약, 실무 영향, 링크, 오른쪽에 원문 화면의 그림(있을 때만).
import { h, safeLink } from "./dom.js";
import { day } from "./format.js";
import { icon } from "./icons.js";
import { titleLink } from "./itemlink.js";
import { HIGH_NAME, isHigh } from "../news/importance.js";
import { kindLabel } from "../news/kind.js";
import { quoteBody, quoteName } from "../news/quote.js";
import { thumb } from "./thumb.js";
import { topicName, topicOf } from "./topics.js";

// 원문 발췌. 요약의 근거가 된 원문 대목을 그대로 보여 준다(EU 공식 자료만).
function excerpt(item) {
  return h("details", { class: "excerpt" }, [
    h("summary", { text: `${quoteName(item.quote)} 보기` }),
    quoteBody(item),
    h("p", { class: "count", text: `출처: ${item.sourceName || "원문"}` }),
  ]);
}

// 왼쪽 칸: 날짜, 종류, 주제
function when(item, topic, named) {
  const kind = kindLabel(item.kind, topicName(topic));
  return h("p", { class: "card-when" }, [
    item.published
      ? h("time", { class: "m-date", datetime: day(item.published), text: day(item.published) })
      : (item.listed ? h("span", { class: "m-date" }, [`${day(item.listed)} `, h("small", { text: "수록" })]) : null),
    kind ? h("span", { class: "m-kind", text: kind }) : null,
    named ? h("a", { class: "m-topic", href: `#news-${topic}`, text: topicName(topic) }) : null,
  ]);
}

function original(item) {
  const link = item.brief && !item.withdrawn ? null : safeLink(item.link, "원문 보기");  // 한 줄 소식은 제목이 곧 원문으로 가는 링크다
  if (link) link.append(icon("out", 14));
  return link;
}

// 제목이 곧 내용인 한 줄 소식(brief)은 날짜, 제목, 출처만 적는다.
// topic: 주제의 이름을 적을지(한 주제의 소식만 놓는 자리에서는 적지 않는다)
// short: 첫 화면처럼 좁은 자리의 짧은 꼴. 요약은 두 줄까지만 보이고 실무 영향, 발췌, 그림은 빼며, 원문으로 가는 링크는 출처 옆에 붙인다
export function card(item, { topic: named = true, short = false } = {}) {
  const topic = topicOf(item);
  const link = original(item);
  const shown = !item.withdrawn;
  const quote = shown && !item.brief && !short && item.quote ? excerpt(item) : null;
  return h("article", { class: "card", "data-topic": topic }, [
    when(item, topic, named),
    h("div", { class: "card-body" }, [
      // 제목을 누르면 국문 요약 화면으로 간다. 제목이 곧 내용인 한 줄 소식은 원문으로 바로 간다.
      h("h3", { class: "card-title" }, [isHigh(item) ? h("span", { class: "m-imp", text: HIGH_NAME }) : null, titleLink(item)]),
      item.sourceName || (short && link) ? h("p", { class: "card-src ref-links" }, [item.sourceName ? h("span", { text: item.sourceName }) : null, short ? link : null]) : null,
      shown ? null : h("p", { class: "card-summary withdrawn", text: "요약 제공을 중단한 소식입니다. 원문에서 확인해 주세요." }),
      shown && !item.brief && item.summary ? h("p", { class: "card-summary", text: item.summary }) : null,
      shown && !item.brief && !short && item.impact ? h("p", { class: "card-impact" }, [h("strong", { text: "실무 영향" }), h("span", { text: item.impact })]) : null,
    ]),
    short ? null : thumb(item),
    !short && (link || quote) ? h("div", { class: "card-foot ref-links" }, [link, quote]) : null,
  ]);
}

// 소식들을 한 판에 가는 선으로 나눠 놓는다. options는 card와 같다
export function newsList(items, options = {}) {
  return h("div", { class: options.short ? "news-list news-short" : "news-list" }, items.map((item) => card(item, options)));
}
