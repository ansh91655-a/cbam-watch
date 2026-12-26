// 문서의 목차. 넓은 화면에서는 왼쪽에 붙어 지금 읽는 조를 표시하고, 그 조가 여러 조를 고치는 개정 조문이거나 작은 제목이 많은 부속서이면 안의 항목까지 펼친다.
// 좁은 화면에서는 접어 두고 눌러서 연다.
import { rowId } from "../../laws/blocks.js";
import { sections } from "../../laws/lines.js";
import { h } from "../../ui/dom.js";
import { count } from "../../ui/format.js";
import { FOLDED } from "./words.js";

const WIDE = "(min-width: 1000px)";   // css/laws.css의 .law-layout이 두 칸이 되는 폭
const READING = 200;                   // 화면 위에서 이만큼 내려온 곳을 지금 읽는 자리로 본다(px)

function jump(event, id, href) {
  event.preventDefault();
  const node = document.getElementById(id);
  if (!node) return;
  const fold = node.closest("details.law-fold");
  if (fold) fold.open = true;
  node.scrollIntoView({ block: "start" });
  history.replaceState(null, "", href);  // 주소만 바꾼다(화면을 다시 그리지 않는다)
}

const link = (id, href, children) => h("a", { href, "data-spot": id, onclick: (event) => jump(event, id, href) }, children);

function entry(act, part) {
  const folded = part.kind in FOLDED;
  const href = `#law-${act.id}.${part.id}`;
  const inner = sections(part);
  return h("li", { "data-kind": part.kind, "data-level": part.level || null }, [
    link(`p-${part.id}`, href, [
      folded ? h("span", { text: FOLDED[part.kind] }) : h("span", {}, [part.ko ? h("b", { text: part.ko }) : null, part.titleKo ? ` ${part.titleKo}` : null]),
      !part.titleKo && part.title && !folded ? h("span", { class: "law-toc-en", lang: "en", text: part.title }) : null,
    ]),
    inner.length ? h("ul", { class: "law-toc-sub" }, inner.map((one) => h("li", { "data-level": one.level },
      link(rowId(part.id, one.at), `${href}.${one.at + 1}`, h("span", { text: one.text }))))) : null,
  ]);
}

// 좁은 화면의 접힌 머리에 적는 말: "이 법령의 목차 (조 36개, 부속서 7개)"
function tally(act) {
  const size = (...kinds) => act.parts.filter((part) => kinds.includes(part.kind)).length;
  return [["조", size("article")], ["절", size("section")], ["부속서", size("annex", "appendix")]].filter(([, number]) => number).map(([name, number]) => `${name} ${count(number)}개`).join(", ");
}

export function contents(act, label) {
  const wide = window.matchMedia(WIDE);
  const fold = h("details", { open: wide.matches ? "" : null }, [
    h("summary", {}, [h("span", { text: label }), h("span", { class: "count", text: tally(act) })]),
    h("ul", {}, act.parts.map((part) => entry(act, part))),
  ]);
  const nav = h("nav", { class: "law-toc", "aria-label": label }, fold);
  wide.addEventListener("change", () => { fold.open = wide.matches; });
  fold.addEventListener("click", (event) => {   // 좁은 화면에서 항목을 고르면 목차를 다시 접는다
    if (!wide.matches && event.target instanceof Element && event.target.closest("a")) fold.open = false;
  });
  return nav;
}

// 화면을 내리는 대로 지금 읽는 조를 목차에 표시한다. 화면을 떠나면 스스로 그만둔다.
export function follow(nav) {
  const marks = [...nav.querySelectorAll("a[data-spot]")].map((node) => ({ link: node, spot: document.getElementById(node.dataset.spot) })).filter((one) => one.spot);
  let asked = false, shown = null;
  const show = () => {
    asked = false;
    if (!nav.isConnected) { window.removeEventListener("scroll", ask); return; }
    let now = null;
    for (const one of marks) {
      if (one.spot.getBoundingClientRect().top > READING) break;
      now = one;
    }
    if (now === shown) return;
    nav.querySelectorAll("[aria-current], li[data-open]").forEach((node) => { node.removeAttribute("aria-current"); node.removeAttribute("data-open"); });
    shown = now;
    if (!now) return;
    now.link.setAttribute("aria-current", "location");
    const home = now.link.closest(".law-toc > details > ul > li");
    home.dataset.open = "";
    if (nav.scrollHeight > nav.clientHeight) {       // 목차가 제 칸 안에서 넘칠 때 지금 항목이 보이게 한다(화면은 움직이지 않는다)
      const top = now.link.getBoundingClientRect().top - nav.getBoundingClientRect().top;
      if (top < 40 || top > nav.clientHeight - 60) nav.scrollTop += top - nav.clientHeight / 3;
    }
  };
  const ask = () => { if (!asked) { asked = true; requestAnimationFrame(show); } };
  window.addEventListener("scroll", ask, { passive: true });
  show();
}
