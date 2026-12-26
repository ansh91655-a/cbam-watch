// 주요 소식: 왼쪽에 큰 사진과 소식 하나, 오른쪽에 다음 소식 다섯 줄, 맨 아래에 주제마다의 소식 수(누르면 그 주제의 목록).
import { newestFirst } from "../../data.js";
import { arrange, pictures } from "../../home/stories.js";
import { empty, h, unsplit } from "../../ui/dom.js";
import { day } from "../../ui/format.js";
import { titleLink } from "../../ui/itemlink.js";
import { thumb } from "../../ui/thumb.js";
import { topicList, topicName, topicOf } from "../../ui/topics.js";
import { section } from "./section.js";

const ROWS = 5;

const meta = (item) => h("p", { class: "story-meta" }, [
  h("time", { text: item.published ? day(item.published) : `${day(item.listed)} 수록` }),
  h("span", { text: topicName(topicOf(item)) }),
  item.sourceName ? h("span", { text: item.sourceName }) : null,
]);
const picture = (item, shown, large = false) => thumb({ ...item, thumb: null }, shown.get(item.id), large);

function topics(items) {
  const rows = topicList().map((topic) => [topic, items.filter((item) => topicOf(item) === topic.code).length]).filter(([, size]) => size);
  return h("ul", { class: "story-topics", "aria-label": "주제별 소식" }, rows.map(([topic, size]) => h("li", {}, h("a", { href: `#news-${topic.code}` }, [h("span", { text: topic.name }), h("b", { text: String(size) })]))));
}

// rows: 먼저 놓을 차례의 소식(중요 소식이 앞), items: 소식 전체
export function stories(rows, items) {
  if (!rows.length) return section("news", { id: "h-news", title: "주요 소식", href: "#news", more: "소식 보기" }, [empty("소식을 불러오지 못했습니다. 잠시 후 다시 시도해 주세요.")]);
  const { main, others, shown } = arrange(rows, pictures(items), ROWS);
  return section("news", { id: "h-news", title: "주요 소식", href: "#news", more: `소식 ${items.length}건 모두 보기` }, [
    h("div", { class: "stories" }, [
      h("article", { class: "story-main" }, [
        picture(main, shown, true), meta(main), h("h3", {}, titleLink(main)),
        main.summary ? h("p", { class: "story-text" }, unsplit(main.summary)) : null,
      ]),
      h("div", { class: "story-rows" }, newestFirst(others).map((item) => h("article", { class: "story" }, [
        h("div", {}, [meta(item), h("h3", {}, titleLink(item))]), picture(item, shown),
      ]))),
    ]),
    topics(items),
  ]);
}
