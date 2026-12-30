// 주소의 #이름으로 화면을 고른다. 주 메뉴 하나가 화면 여럿을 묶을 수 있다(묶음은 js/nav/map.js에 있고, 주 메뉴의 링크에는 묶음의 이름을 data-key로 적는다).
// 화면의 이름이 아닌 주소(#rule, #glossary처럼 잘못 적었거나 없어진 주소)는 없는 주소를 안내하는 화면(views/missing.js)으로 보낸다.
// 이름 뒤에 -값을 붙여 화면에 값을 넘긴다(예: #news-price, #rules-uk, #calendar-2027, #roadmap-operator, #prepare-operator, #prepare-operator.o-kets, #calc-72081000, #ukcalc-72081000, #countries-72081000.KR-CN, #item-20261110-ec-news-1a22d2, #law-32023R0956.art-7, #law-32023R0956.art-7.2, #qa-operator.s4, #qa-q4-12, #changes-32023R0956, #pdf-guide-3.p12, #sector-steel, #report-b, #report-goods.72081000, #handbook-defaults, #handbook-defaults.markup, #search-기본값).
// 스크롤 자리도 여기에서 맡는다. 링크를 눌러 옮겨 가면 맨 위에서 시작하고, 뒤로·앞으로 가기로 돌아오면 보던 자리로 돌려놓는다.
// 지금 보고 있는 화면의 링크를 다시 누르면 그 화면을 처음 모습으로 다시 그린다.
// 조각을 적은 주소(#law-….art-7, #handbook-….<절>, #changes-….art-7)는 돌아왔을 때에도 화면이 그 조각으로 옮겨 간다(주소가 가리키는 곳이 보던 자리보다 앞선다).
// 그 화면들은 차례에서 조각을 고르면 주소를 그 조각의 것으로 바꿔 두므로, 돌아오면 마지막에 고른 조각에서 시작한다.

import { groupOf } from "./nav/map.js";

const VIEWS = ["home", "news", "toolkit", "report", "item", "rules", "procedure", "price", "calc", "ukcalc", "countries", "calendar", "roadmap", "prepare", "docs", "laws", "qa", "law", "changes", "pdf", "terms", "cn", "sector", "handbook", "about", "feedback", "design", "search"];
export const MISSING = "missing";  // 없는 주소로 왔을 때 보여 주는 화면의 이름(주소로는 쓰지 않는다)
const CLICK_MS = 800; // 링크를 누른 뒤 이 시간 안에 주소가 바뀌면 그 누름 때문에 바뀐 것으로 본다
const OWN_PLACE = /^#(law|handbook|changes)-[^.]*[.]|^#qa-q|[.]role-/; // 화면이 스스로 그 자리로 옮겨 가는 주소
let clickedAt = -Infinity;
let here = location.hash; // 지금 보고 있는 화면의 주소

// 링크가 아닌 것(검색 칸)이 화면을 옮길 때 쓴다. 링크를 누른 것처럼 새 화면의 맨 위에서 시작한다.
// 이미 그 주소에 있으면 아무것도 하지 않고 false를 돌려준다.
export function visit(hash) {
  if (location.hash === hash) return false;
  clickedAt = performance.now();
  location.hash = hash;
  return true;
}

// 주소의 글(# 뒤)을 화면의 이름과 넘길 값으로 가른다. 글이 없으면 첫 화면이고, 이름이 화면의 것이 아니면 없는 주소를 안내하는 화면이다
// (값으로 주소의 글을 그대로 넘긴다). main은 '본문으로 건너뛰기'가 가리키는 자리라 첫 화면으로 본다.
export function route(hash) {
  const text = String(hash || "").replace(/^#/, "");
  const [name, ...rest] = text.split("-");
  if (VIEWS.includes(name)) return { name, arg: rest.join("-") };
  return text && text !== "main" ? { name: MISSING, arg: text } : { name: "home", arg: "" };
}

export function current() {
  return route(location.hash);
}

// 주 메뉴에서 지금 화면이 든 묶음을 표시한다. 메뉴에 없는 화면(검색, 색 변형)에서는 아무것도 표시하지 않는다.
export function markNav(name) {
  const group = groupOf(name);
  for (const link of document.querySelectorAll(".site-nav > a")) {
    if (group && link.dataset.key === group.key) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
}

// 화면은 그대로 두고 주소만 바꾼다(넘겨받은 값을 다 쓴 뒤에 주소에서 뗄 때). 떠날 때의 스크롤 자리도 바뀐 주소로 기억한다.
export function rename(hash) {
  history.replaceState(null, "", hash);
  here = hash;
}

// 없앤 화면의 주소로 온 사람을 옮겨 간 화면으로 보낸다. 뒤로 가기를 눌렀을 때 없앤 주소로 되돌아오지 않게 기록을 바꿔 쓴다.
export function moveTo(hash) {
  location.replace(hash);
  return "";
}

// 화면에 있는 접는 칸들과, 저마다 펼쳐져 있는지. 뒤로 가기로 돌아왔을 때 펼쳐 보던 것을 다시 펼친다(접힌 채로 두면 읽던 글이 사라지고 스크롤 자리도 어긋난다).
// 접는 칸은 details이거나, 누르면 펼치는 단추(data-fold. 해설서의 근거 문장)다.
const folds = () => [...document.querySelectorAll("main details, main button[data-fold]")];
const isOpen = (fold) => (fold.matches("button") ? fold.getAttribute("aria-expanded") === "true" : fold.open);
function turnFold(fold, open) {
  if (isOpen(fold) === open) return;
  if (fold.matches("button")) fold.click();
  else fold.open = open;
}

function reopen(open) {
  const now = folds();
  if (now.length === open.length) now.forEach((fold, at) => turnFold(fold, open[at]));
}

// 화면이 두 번 그려질 때까지 기다린다. 그림과 품목 정보는 화면이 놓인 다음 차례에 채워지고, 그때 위쪽이 길어지면 자리가 밀린다.
const settled = () => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)));

// 지금 주소와 같은 링크를 그냥 눌렀는지(새 창으로 여는 누름, 화면이 이미 처리한 누름은 뺀다)
function samePlace(event) {
  if (event.defaultPrevented || event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return false;
  const link = event.target instanceof Element ? event.target.closest("a[href^='#']") : null;
  return Boolean(link && !link.target && link.hash && link.hash === location.hash);
}

export function onRoute(handler) {
  const left = new Map(); // 주소 → 그 화면을 떠날 때의 스크롤 자리와 접는 칸들의 모습: { y, open }
  let lastY = 0;
  let turn = 0;        // 몇 번째 옮김인지. 기다리는 사이에 다시 옮겨 갔는지 이 수로 안다
  let drawing = false; // 화면을 바꿔 그리는 동안의 스크롤은 사람이 한 것이 아니다
  window.addEventListener("scroll", () => { if (!drawing) lastY = window.scrollY; }, { passive: true });
  document.addEventListener("click", (event) => {
    const link = event.target instanceof Element ? event.target.closest("a[href^='#']") : null;
    if (link) clickedAt = performance.now();
  }, true);
  document.addEventListener("click", (event) => {
    if (!samePlace(event)) return;
    event.preventDefault();
    history.replaceState(null, "", location.hash);   // 방문 기록에 남긴 조건(소식, 질의응답)을 지워 처음 모습으로 연다
    window.dispatchEvent(new HashChangeEvent("hashchange"));
  });
  window.addEventListener("hashchange", async () => {
    left.set(here, { y: lastY, open: folds().map(isOpen) });
    here = location.hash;
    const mine = ++turn;
    const byLink = performance.now() - clickedAt < CLICK_MS;
    clickedAt = -Infinity;
    const back = byLink ? null : left.get(here);
    const top = back ? back.y : 0;
    drawing = true;
    await handler(current());
    if (back) reopen(back.open);
    window.scrollTo(0, top);
    if (back && !OWN_PLACE.test(here)) {
      await settled();
      if (turn !== mine) return;   // 기다리는 사이에 다른 화면으로 옮겨 갔다
      window.scrollTo(0, top);
    }
    lastY = top;
    drawing = false;
  });
  handler(current());
}
