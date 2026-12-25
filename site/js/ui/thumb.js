// 원문 화면을 줄인 그림(item.thumb). 소식 줄의 오른쪽 끝에 가는 테두리만 두고 그대로 놓는다. 그림이 없는 소식에는 아무것도 놓지 않는다.
// 꾸밈이므로 읽어 주지 않는다. 누르면 제목과 같은 곳(국문 요약 화면, 한 줄 소식이면 원문)으로 간다.
import { h, safeLink } from "./dom.js";
import { hasPage } from "./itemlink.js";

export function thumb(item) {
  if (!item.thumb) return null;
  const attrs = { class: "thumb", tabindex: "-1", "aria-hidden": "true" };
  const box = hasPage(item) ? h("a", { href: `#item-${item.id}`, ...attrs }) : safeLink(item.link, "", attrs);
  if (!box) return null;
  box.append(h("img", { src: item.thumb, alt: "", loading: "lazy", decoding: "async", width: 480, height: 300, onerror: () => box.remove() }));
  return box;
}
