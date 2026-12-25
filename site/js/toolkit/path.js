// 업무 순서로 찾기: 대상 확인에서 비용과 지원까지, 단계마다 먼저 볼 자료와 이 사이트의 메뉴를 잇는다. 단계와 링크는 data/toolkit.json의 path에 있다.
import { h, safeLink } from "../ui/dom.js";
import { icon } from "../ui/icons.js";
import { cardPhoto } from "../ui/photo.js";
import { standing } from "./shelf.js";

// 자료를 가리키는 링크는 그 자료가 게시되어 있고 지난 것이 아닐 때만 보인다
function link(row, items, today) {
  if (row.href) return h("a", { href: row.href }, [icon("next", 15), h("span", { text: row.text })]);
  const item = items.find((one) => one.id === row.item);
  if (!item || item.withdrawn || standing(item, today).past) return null;
  const node = safeLink(item.link, "", { "aria-label": `${row.text}(새 창)` });
  if (node) node.append(icon("out", 15), h("span", { text: row.text }));
  return node;
}

export function pathBlock(path, items, today) {
  if (!(path || []).length) return null;
  return h("section", { class: "stack", "aria-labelledby": "h-path" }, [
    h("div", { class: "sec-head" }, h("h2", { id: "h-path", text: "업무 순서로 찾기" })),
    h("ol", { class: "work-path", role: "list" }, path.map((step, at) => h("li", {}, [
      cardPhoto(step.photo, "work-photo"),
      h("div", { class: "work-body" }, [
        h("h3", {}, [h("span", { class: "work-no", text: at + 1 }), h("span", { text: step.name })]),
        h("p", { text: step.about }),
        h("ul", {}, step.links.map((row) => link(row, items, today)).filter(Boolean).map((node) => h("li", {}, node))),
      ]),
    ]))),
  ]);
}
