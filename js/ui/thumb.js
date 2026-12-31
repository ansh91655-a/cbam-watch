// 소식 줄의 왼쪽 그림. 원문 화면을 줄인 그림(item.thumb)이 있으면 그것을, 없으면 내용에 맞춰 고른 자료 사진(photo, news/photo.js)을 놓는다. 둘 다 없으면 놓지 않는다.
// 꾸밈이므로 읽어 주지 않는다. 누르면 제목과 같은 곳(국문 요약 화면, 한 줄 소식이면 원문)으로 간다.
import { SIZE } from "../photo/size.js";
import { h, safeLink } from "./dom.js";
import { hasPage } from "./itemlink.js";

// 크게 놓는 자리(첫 화면의 주요 소식)에는 화면에 맞는 크기를 브라우저가 고르게 둘을 적어 준다. 자리의 너비는 css/home.css의 .stories를 따른다
const LARGE = (photo) => ({ srcset: `assets/photos/${photo}-card.webp ${SIZE.card[0]}w, assets/photos/${photo}-cardbig.webp ${SIZE.cardbig[0]}w`, sizes: "(max-width: 1000px) 94vw, (max-width: 1799px) 660px, (max-width: 2199px) 790px, 920px" });

export function thumb(item, photo = "", large = false) {
  if (!item.thumb && !photo) return null;
  const [width, height] = item.thumb ? [480, 300] : SIZE.card;
  const attrs = { class: item.thumb ? "thumb" : "thumb thumb-photo", tabindex: "-1", "aria-hidden": "true" };
  const box = hasPage(item) ? h("a", { href: `#item-${item.id}`, ...attrs }) : safeLink(item.link, "", attrs);
  if (!box) return null;
  box.append(h("img", { alt: "", loading: "lazy", decoding: "async", width, height, ...(large && photo && !item.thumb ? LARGE(photo) : {}), src: item.thumb || `assets/photos/${photo}-card.webp`, onerror: () => box.remove() }));
  return box;
}
