// 삽화: assets/art/<이름>.svg를 읽어 끼워 넣는다. 파일에는 모양만 있고 색은 css/art.css가 정한다(색 변형마다 다르다). 그래서 <img>로 걸지 않는다.
// 그림은 꾸밈이라 화면 낭독기에는 읽히지 않는다. 파일을 읽지 못하면 자리를 비워 둔다. 파일은 tools/art/iso가 만든다.
import { h } from "./dom.js";

const NAME = /^[a-z][a-z-]{1,40}$/;
const cache = new Map();

function load(name) {
  if (!cache.has(name)) {
    cache.set(name, fetch(`assets/art/${name}.svg`)
      .then((response) => (response.ok ? response.text() : ""))
      .then((text) => {
        const root = text ? new DOMParser().parseFromString(text, "image/svg+xml").documentElement : null;
        return root && root.nodeName === "svg" ? root : null;
      })
      .catch(() => null));
  }
  return cache.get(name);
}

// 화면에 가까워지면 읽는다. eager이면 바로 읽는다(화면 맨 위의 그림, 인쇄할 화면의 그림)
// 화면마다 새로 그리므로 자리(holder)가 문서에서 떨어지면 지켜보기도 함께 끝난다.
const near = typeof IntersectionObserver === "function"
  ? new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      near.unobserve(entry.target);
      put(entry.target);
    }
  }, { rootMargin: "400px" })
  : null;

function put(holder) {
  load(holder.dataset.art).then((root) => { if (root) holder.replaceChildren(document.importNode(root, true)); });
}

// dark: 어두운 면(화면 머리 띠) 위에 놓는 그림
export function art(name, { dark = false, eager = false, className = "" } = {}) {
  if (!NAME.test(String(name || ""))) return null;
  const holder = h("div", { class: `art ${className}`.trim(), "aria-hidden": "true", "data-art": name, "data-on": dark ? "dark" : null });
  if (eager || !near) put(holder);
  else near.observe(holder);
  return holder;
}

// 아직 읽지 않은 그림까지 모두 읽는다. 인쇄할 화면은 아래쪽까지 내려가 보지 않아도 그림이 다 있어야 한다(해설서 전체 보기).
export function artAll(root) {
  for (const holder of root.querySelectorAll(".art")) {
    if (holder.firstElementChild) continue;
    if (near) near.unobserve(holder);
    put(holder);
  }
}

// 문서 하나의 화면에 놓는 삽화: 한 부문만 다루는 문서는 그 부문의 그림, 나머지는 법령집
const BY_SECTOR = { "guide-5a": "cement", "guide-5b": "hydrogen", "guide-5c": "fertilisers", "guide-5d": "steel", "guide-5e": "aluminium", "guide-5f": "electricity" };
const SECTORS = new Set(Object.values(BY_SECTOR));
export function lawArt(id) {
  const sector = BY_SECTOR[id] || String(id || "").replace(/^(fact|imp|faq)-/, "");
  return SECTORS.has(sector) ? `sector-${sector}` : "laws";
}
