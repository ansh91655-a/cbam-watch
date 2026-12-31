// 소식 하나의 국문 요약. 원문으로 가기 전에 이 화면에서 요약, 실무 영향, 원문 발췌를 먼저 읽는다.
// 주소는 #item-<소식 번호>이고, 새 소식 구독(RSS)의 링크도 이 화면으로 온다.
import * as data from "../data.js";
import { HIGH_NAME, isHigh } from "../news/importance.js";
import { kindLabel } from "../news/kind.js";
import { photosFor } from "../news/photo.js";
import { SIZE } from "../photo/size.js";
import { quoteBody, quoteName, quoteNote } from "../news/quote.js";
import { guideLink } from "../toolkit/entry.js";
import { isAside } from "../toolkit/shelf.js";
import { empty, fill, h, safeLink, unsplit } from "../ui/dom.js";
import { gloss } from "../ui/gloss.js";
import { day } from "../ui/format.js";
import { icon } from "../ui/icons.js";
import { newsList } from "../ui/card.js";
import { lawRefs } from "../ui/lawrefs.js";
import { shareButton } from "../ui/share.js";
import { topicName, topicOf } from "../ui/topics.js";
import { unloaded } from "../ui/unloaded.js";

const RELATED = 4;

// 원문이 열리는 사이트의 이름(주소의 호스트)
function hostOf(link) {
  try {
    return new URL(String(link)).hostname.replace(/^www\./, "");
  } catch (error) {
    return "";
  }
}

function head(item, topic) {
  const date = data.dateOf(item);
  return h("div", { class: "view-head bleed item-head" }, h("div", { class: "band-inner" }, [
    h("a", { class: "back", href: `#news-${topic}` }, [icon("back", 16), h("span", { text: `${topicName(topic)} 소식 목록` })]),
    h("h1", {}, unsplit(item.title)),
    h("p", { class: "item-meta" }, [
      date ? h("time", { datetime: day(date), text: day(date) }) : null,
      kindLabel(item.kind, topicName(topic)) ? h("span", { text: item.kind }) : null,
      item.sourceName ? h("span", { text: item.sourceName }) : null,
      isHigh(item) ? h("span", { class: "m-imp", text: HIGH_NAME }) : null,
      shareButton(),
    ]),
  ]));
}

function excerpt(item) {
  return h("section", { class: "item-excerpt", "aria-labelledby": "h-excerpt" }, [
    h("h2", { id: "h-excerpt", text: quoteName(item.quote) }),
    quoteBody(item),
    h("p", { class: "count", text: quoteNote(item.quote) }),
  ]);
}

// 목록에서 보인 그림을 이 화면에서도 보인다: 원문 화면을 줄인 그림이나 내용에 맞춰 고른 자료 사진. 꾸밈이므로 읽어 주지 않는다
function picture(item, photo) {
  if (item.withdrawn || (!item.thumb && !photo)) return null;
  const [width, height] = item.thumb ? [480, 300] : SIZE.card;
  const image = h("img", { class: item.thumb ? "item-shot" : "item-photo", alt: "", decoding: "async", width, height, src: item.thumb || `assets/photos/${photo}-card.webp` });
  image.addEventListener("error", () => image.remove());
  return image;
}

function facts(item, topic, photo) {
  const rows = [
    ["원문 게시일", item.published ? day(item.published) : ""],
    ["수록일", item.listed ? day(item.listed) : ""],
    ["요약 수정일", item.revised ? day(item.revised) : ""],
    ["종류", kindLabel(item.kind, "")],
    ["출처", item.sourceName || ""],
  ].filter(([, value]) => value);
  const tags = (item.topics || []).filter(Boolean).join(", ");
  return h("aside", { class: "panel item-facts", "aria-label": "소식 정보" }, [
    picture(item, photo),
    h("dl", {}, [
      ...rows.flatMap(([name, value]) => [h("dt", { text: name }), h("dd", { text: value })]),
      h("dt", { text: "주제" }), h("dd", {}, h("a", { href: `#news-${topic}`, text: topicName(topic) })),
      tags ? h("dt", { text: "관련 태그" }) : null, tags ? h("dd", { class: "item-tags", text: tags }) : null,
    ]),
  ]);
}

function body(item, refs) {
  const host = hostOf(item.link);
  const source = safeLink(item.link, "원문 열기", { class: "btn btn-main" });
  if (source) source.append(icon("out", 15));
  return h("article", { class: "item-body" }, [
    item.withdrawn
      ? h("p", { class: "item-summary withdrawn", text: "요약 제공을 중단한 소식입니다. 원문에서 확인해 주세요." })
      : (item.summary ? h("p", { class: "item-summary", text: item.summary }) : h("p", { class: "item-summary withdrawn", text: "별도 요약 없이 제목과 원문 링크만 제공하는 소식입니다." })),
    !item.withdrawn && item.impact ? h("p", { class: "item-impact" }, [h("strong", { text: "실무 영향" }), h("span", { text: item.impact })]) : null,
    !item.withdrawn && item.quote ? excerpt(item) : null,
    item.withdrawn ? null : lawRefs(refs, "관련 법령과 조문"),
    source ? h("div", { class: "item-actions" }, [source, item.withdrawn ? null : guideLink(item, { class: "btn" }), host ? h("span", { class: "count", text: `${host}에서 열립니다` }) : null]) : null,
    // 제목만 옮겨 실은 소식(brief)에는 요약이 없으므로 요약이라고 부르지 않는다
    h("p", { class: "item-note", text: item.brief ? "제목만 국문으로 제공하는 소식입니다. 내용은 원문에서 확인해 주세요." : "이 요약은 원문을 바탕으로 정리한 참고 자료입니다. 정확한 내용은 원문에서 확인해 주세요." }),
  ]);
}

export async function render(main, id) {
  const items = data.newestFirst(await data.items());
  const item = items.find((entry) => entry.id === id);
  if (!item) {
    const target = (await data.moved())[id];  // 다른 소식과 하나로 묶인 소식이면 남긴 소식으로 넘긴다
    if (target) {
      window.location.replace(`#item-${target}`);
      return "소식";
    }
    const lost = data.missed("items");   // 자료를 받지 못한 것이면 소식이 없다고 말하지 않는다
    fill(main,
      h("div", { class: "view-head bleed" }, h("div", { class: "band-inner" }, [h("h1", { text: lost ? "소식을 불러오지 못했습니다" : "소식을 찾지 못했습니다" })])),
      lost ? unloaded("소식을") : empty("주소가 변경되었거나 제공이 중단된 소식일 수 있습니다."),
      h("p", {}, h("a", { class: "btn", href: "#news", text: "소식 목록으로 이동" })),
    );
    return "소식";
  }
  const topic = topicOf(item);
  const refs = (await data.refs()).items[item.id];  // 글에 또렷이 적힌 법령과 조문만 이어져 있다
  const related = items.filter((entry) => entry.id !== item.id && !entry.withdrawn && !isAside(entry) && topicOf(entry) === topic).slice(0, RELATED);
  const photos = photosFor(items);
  fill(main,
    head(item, topic),
    h("div", { class: "cols item-cols" }, [body(item, refs), facts(item, topic, photos.get(item.id))]),
    related.length ? h("section", { class: "stack", "aria-labelledby": "h-related" }, [
      h("div", { class: "sec-head" }, [h("h2", { id: "h-related", text: `${topicName(topic)}의 다른 소식` }), h("a", { href: `#news-${topic}`, text: "모두 보기" })]),
      newsList(related, { topic: false, short: true, photos }),
    ]) : null,
  );
  // 요약과 실무 영향의 글에 나온 용어에 풀이를 단다(영국 CBAM의 출처에서 온 소식에는 그 범위의 풀이를 단다)
  gloss(main, ".item-summary:not(.withdrawn), .item-impact > span", { item: item.id });
  return item.title || "소식";
}
