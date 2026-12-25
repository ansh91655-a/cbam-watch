// 첫 화면의 '주제별 소식': 주제마다 한 줄에 이름과 소식의 수(누르면 그 주제의 목록), 가장 최근 소식의 제목(누르면 그 소식의 국문 요약).
// 소식이 없는 주제도 흐리게 두어 무엇을 다루는 사이트인지 알 수 있게 한다. 폰에서는 이름과 수만 두 칸으로 놓는다(home-panels.css).
import { h } from "../../ui/dom.js";
import { titleLink } from "../../ui/itemlink.js";
import { topicList, topicOf } from "../../ui/topics.js";
import { panelHead } from "./panelhead.js";

function row(topic, mine) {
  return h("li", { "data-topic": topic.code, "data-empty": mine.length ? null : "true" }, [
    h("a", { class: "ti-topic", href: `#news-${topic.code}` }, [h("span", { class: "topic-mark", text: topic.name }), h("span", { class: "ti-n", text: `${mine.length}건` })]),
    h("span", { class: "ti-last" }, mine.length ? titleLink(mine[0]) : h("span", { text: "게시된 소식이 없습니다" })),
  ]);
}

export function topicsPanel(items) {
  const rows = topicList().map((topic) => [topic, items.filter((item) => topicOf(item) === topic.code)]).filter(([topic, mine]) => mine.length || topic.code !== "etc");
  return h("section", { class: "panel b-7", "aria-labelledby": "h-topics" }, [
    panelHead("h-topics", "news", "주제별 소식", "#news", "소식 모두 보기"),
    h("ul", { class: "topic-index" }, rows.map(([topic, mine]) => row(topic, mine))),
  ]);
}
