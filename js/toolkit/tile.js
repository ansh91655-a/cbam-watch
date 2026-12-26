// 기업 활용 자료 하나의 칸: 왼쪽에 종류를 나타내는 표지 그림, 오른쪽에 종류와 낸 곳, 이름, 한 줄 설명, 이어 볼 곳.
import { h } from "../ui/dom.js";
import { day } from "../ui/format.js";
import { hasPage } from "../ui/itemlink.js";
import { cover } from "./cover.js";
import { gist, guideLink, state, toolName } from "./entry.js";
import { kindOf } from "./kinds.js";

export function tile({ item, label, past = false }) {   // past: 지난해의 공고라 눈에 띄게 하지 않는다
  const kind = kindOf(item);
  const text = gist(item);
  const more = [guideLink(item), hasPage(item) ? h("a", { href: `#item-${item.id}`, "aria-label": `국문 요약: ${item.name || item.title}`, text: "국문 요약" }) : null].filter(Boolean);
  return h("li", { class: "tile", "data-open": label && !past ? "" : null }, [
    cover(kind.form),
    h("div", { class: "tile-body" }, [
      h("p", { class: "tile-kind" }, [h("b", { text: kind.name }), state(label, !past)]),
      h("h3", {}, toolName(item)),
      text ? h("p", { class: "tile-text", text }) : null,
      h("p", { class: "tile-meta" }, [h("span", { text: item.maker || item.sourceName || "" }), item.published ? h("time", { datetime: day(item.published), text: day(item.published) }) : null]),
      more.length ? h("p", { class: "tile-more" }, more) : null,
    ]),
  ]);
}

export const tiles = (rows) => h("ul", { class: "tiles" }, rows.map(tile));
