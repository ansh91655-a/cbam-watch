// 첫 화면의 '주제별 소식': 주제마다 소식의 수와 가장 최근 소식의 제목. 소식이 없는 주제도 흐리게 두어 무엇을 다루는 사이트인지 알 수 있게 한다.
// 폰에서는 제목이 몇 자만 보이고 잘리므로 주제 이름과 수만 남긴다(home-panels.css).
import { h } from "../../ui/dom.js";
import { icon } from "../../ui/icons.js";
import { topicList, topicOf } from "../../ui/topics.js";
import { panelHead } from "./panelhead.js";

function tile(topic, mine) {
  return h("a", { class: "tile", href: `#news-${topic.code}`, "data-topic": topic.code, "data-empty": mine.length ? null : "true" }, [
    h("span", { class: "chipicon" }, icon(topic.code, 18)),
    h("span", { class: "tile-name" }, [h("span", { text: topic.name }), h("span", { class: "tile-n", text: mine.length })]),
    h("span", { class: "tile-sub", text: mine.length ? mine[0].title : "게시된 소식이 없습니다" }),
  ]);
}

export function topicsPanel(items) {
  const rows = topicList().map((topic) => [topic, items.filter((item) => topicOf(item) === topic.code)]).filter(([topic, mine]) => mine.length || topic.code !== "etc");
  return h("section", { class: "panel b-7", "aria-labelledby": "h-topics" }, [
    panelHead("h-topics", "news", "주제별 소식", "#news", "소식 모두 보기"),
    h("div", { class: "tiles tiles-topics" }, rows.map(([topic, mine]) => tile(topic, mine))),
  ]);
}
