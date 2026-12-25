// 소식 한 건의 줄과 그 줄을 모은 판. 어느 화면에서나 같은 짜임으로 쓴다: 왼쪽에 그림(ui/thumb.js), 오른쪽에 날짜와 출처, 제목, 요약, 실무 영향, 링크.
// 그림이 없는 소식은 그 자리에 날짜와 출처를 놓아 제목의 왼쪽 끝을 맞춘다.
import { h, safeLink } from "./dom.js";
import { day } from "./format.js";
import { icon } from "./icons.js";
import { titleLink } from "./itemlink.js";
import { HIGH_NAME, isHigh } from "../news/importance.js";
import { kindLabel } from "../news/kind.js";
import { APART } from "../news/photo.js";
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

// 제목 위의 한 줄(그림이 없으면 왼쪽 칸): 날짜, 주제, 종류, 출처
function meta(item, topic, named) {
  const kind = kindLabel(item.kind, topicName(topic));
  return h("p", { class: "card-meta" }, [
    item.published
      ? h("time", { class: "m-date", datetime: day(item.published), text: day(item.published) })
      : (item.listed ? h("span", { class: "m-date" }, [`${day(item.listed)} `, h("small", { text: "수록" })]) : null),
    named ? h("a", { class: "m-topic", href: `#news-${topic}`, text: topicName(topic) }) : null,
    kind ? h("span", { text: kind }) : null,
    item.sourceName ? h("span", { text: item.sourceName }) : null,
  ]);
}

function original(item) {
  const link = item.brief && !item.withdrawn ? null : safeLink(item.link, "원문 보기");  // 한 줄 소식은 제목이 곧 원문으로 가는 링크다
  if (link) link.append(icon("out", 14));
  return link;
}

// 제목이 곧 내용인 한 줄 소식(brief)은 그림 없이 날짜, 출처, 제목만 적는다.
// topic: 주제의 이름을 적을지(한 주제의 소식만 놓는 자리에서는 적지 않는다)
// short: 첫 화면처럼 좁은 자리의 짧은 꼴. 그림을 줄이고 요약은 두 줄까지만 보이며 실무 영향과 발췌는 뺀다
// photo: 원문 화면의 그림이 없을 때 놓을 자료 사진의 이름(내용과 맞는 사진이 없으면 비어 있다)
// again: 원문 화면의 그림이 바로 위의 몇 줄에 이미 있어 놓지 않을지(한 법안의 소식들은 그림이 같다)
export function card(item, { topic: named = true, short = false, photo = "", again = false } = {}) {
  const topic = topicOf(item);
  const link = original(item);
  const shown = !item.withdrawn;
  const quote = shown && !item.brief && !short && item.quote ? excerpt(item) : null;
  const picture = item.brief || again ? null : thumb(item, photo);
  const about = meta(item, topic, named);
  return h("article", { class: `card${picture ? "" : " card-plain"}${item.brief ? " card-brief" : ""}`, "data-topic": topic }, [
    picture || about,
    h("div", { class: "card-body" }, [
      picture ? about : null,
      // 제목을 누르면 국문 요약 화면으로 간다. 제목이 곧 내용인 한 줄 소식은 원문으로 바로 간다.
      h("h3", { class: "card-title" }, [isHigh(item) ? h("span", { class: "m-imp", text: HIGH_NAME }) : null, titleLink(item)]),
      shown ? null : h("p", { class: "card-summary withdrawn", text: "요약 제공을 중단한 소식입니다. 원문에서 확인해 주세요." }),
      shown && !item.brief && item.summary ? h("p", { class: "card-summary", text: item.summary }) : null,
      shown && !item.brief && !short && item.impact ? h("p", { class: "card-impact" }, [h("strong", { text: "실무 영향" }), h("span", { text: item.impact })]) : null,
    ]),
    link || quote ? h("div", { class: "card-foot ref-links" }, [link, quote]) : null,
  ]);
}

// 소식들을 한 판에 가는 선으로 나눠 놓는다. options는 card와 같다.
// photos: 소식마다 놓을 자료 사진. 화면이 소식 전체에서 한 번 골라 넘긴다(news/photo.js의 photosFor)
export function newsList(items, { photos = new Map(), ...options } = {}) {
  const repeats = (item, at) => Boolean(item.thumb) && items.slice(Math.max(0, at - APART), at).some((other) => other.thumb === item.thumb);
  return h("div", { class: options.short ? "news-list news-short" : "news-list" },
    items.map((item, at) => card(item, { ...options, photo: photos.get(item.id), again: repeats(item, at) })));
}
