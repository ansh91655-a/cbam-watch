// 문서 하나의 원문 PDF와 번역 PDF를 쪽마다 나란히 보는 화면. #pdf-<문서 id>.p<쪽> 꼴의 주소로 쪽을 바로 가리킬 수 있다.
// 번역 PDF는 원문과 같은 쪽, 같은 자리에 번역을 앉힌 것이라 한 번의 스크롤로 두 쪽을 함께 본다.
import * as data from "../data.js";
import { findBar } from "../pdf/findbar.js";
import { address, sheets } from "../pdf/sheets.js";
import { band } from "../ui/band.js";
import { empty, fill, h } from "../ui/dom.js";
import { bytes, count } from "../ui/format.js";
import { icon } from "../ui/icons.js";
import { outMark } from "../ui/outmark.js";
import { groupTabs } from "../ui/tabs.js";
import { stateLine } from "./law/state.js";

const MODES = [["both", "원문·번역"], ["en", "원문"], ["ko", "번역"]];
const ZOOMS = [0.75, 1, 1.25, 1.5, 2];
const NARROW = "(max-width: 760px)";
const NOTE = "번역 PDF는 원문과 같은 위치에 번역문을 배치한 이 사이트의 비공식 자료입니다. 배치할 수 없는 일부 문단, 그림 속 글자, 머리말·꼬리말, 가로 방향의 쪽은 원문 그대로 표시됩니다.";
const USE = "본문은 드래그해 복사할 수 있습니다. 문서 전체에서 검색하려면 도구 모음의 검색란을 이용해 주세요.";
const TITLE = "PDF 나란히 보기";
let open = null;  // 지금 열어 둔 것. 화면을 떠나면 닫는다

// 싣고 있는 글을 뒤의 규정이 다시 고쳤으면 PDF에서도 알린다(관보의 PDF에는 그 뒤의 개정이 없다)
const outdated = (state) => Boolean(state) && (state.key === "behind" || Boolean(state.parts));

// 일부 쪽만 실은 법령(나라별 표가 수천 쪽인 것)의 알림: 온 쪽 수와 실은 쪽
function partNote(entry) {
  if (!entry.part) return null;
  const spans = entry.part.kept.map(([first, last]) => (first === last ? `${count(first)}` : `${count(first)}~${count(last)}`)).join(", ");
  const what = entry.part.about ? `${entry.part.about}만 선별해 ` : "";
  return h("p", { text: `이 법령의 관보 PDF는 총 ${count(entry.part.of)}쪽입니다. 국가별 기본값 표가 대부분이어서 ${what}${count(entry.pages)}쪽을 수록했습니다(관보 ${spans}쪽). 나머지는 EUR-Lex 원문 PDF에서 확인할 수 있습니다.` });
}

function close() {
  if (!open) return;
  open.find.close();
  window.removeEventListener("keydown", open.onKey);
  open.pages.close();
  window.removeEventListener("scroll", open.onScroll);
  window.removeEventListener("resize", open.onResize);
  window.removeEventListener("hashchange", open.onLeave);
  open = null;
}

export async function render(main, arg) {
  const [id, at = ""] = String(arg || "").split(".");
  close();
  const [acts, docs] = await Promise.all([data.laws(), data.pdfs()]);
  const act = acts.find((one) => one.id === id);
  const entry = docs[id];
  if (!act || !entry) {
    fill(main, band(TITLE, "", groupTabs("laws")), empty("이 문서의 PDF를 찾지 못했습니다."),
      h("p", {}, h("a", act ? { href: `#law-${id}`, text: "이 문서를 본문으로 보기" } : { href: "#laws", text: "규정 원문 목록으로" })));
    return TITLE;
  }
  document.body.dataset.wide = "";
  const state = { mode: window.matchMedia(NARROW).matches ? "ko" : "both", zoom: 1 };
  const failed = h("p", { class: "pdf-failed", role: "alert", hidden: "" });
  const pages = sheets(entry, state, (side) => {
    failed.textContent = `${side === "en" ? "원문" : "번역"} PDF를 불러오지 못했습니다. 아래 링크에서 파일을 직접 열어 주세요.`;
    failed.hidden = false;
  });
  // 보는 방식과 크기는 이 틀에 적어 두고 꾸밈이 따라간다
  const frame = h("div", { class: "pdf-view", "data-mode": state.mode, style: "--pdf-zoom: 1" }, [
    h("div", { class: "pdf-heads", "aria-hidden": "true" }, [h("span", { "data-side": "en", text: "원문" }), h("span", { "data-side": "ko", text: "번역(비공식)" })]),
    h("div", { class: "pdf-frame" }, pages.node),
  ]);

  const modes = MODES.map(([key, text]) => h("button", { type: "button", text, "aria-pressed": String(key === state.mode), onclick: () => {
    const number = pages.page(bar.getBoundingClientRect().bottom + 8);
    state.mode = key;
    frame.dataset.mode = key;
    modes.forEach((button, index) => button.setAttribute("aria-pressed", String(MODES[index][0] === key)));
    pages.go(number);
    pages.refresh();
    find.again();   // 찾는 쪽(원문, 번역)이 달라졌다
  } }));
  const zoomText = h("span", { class: "pdf-zoom", "aria-live": "polite", text: "100%" });
  const zoom = (step) => {
    const index = Math.min(ZOOMS.length - 1, Math.max(0, ZOOMS.indexOf(state.zoom) + step));
    if (ZOOMS[index] === state.zoom) return;
    const number = pages.page(bar.getBoundingClientRect().bottom + 8);
    state.zoom = ZOOMS[index];
    frame.style.setProperty("--pdf-zoom", String(state.zoom));
    zoomText.textContent = `${Math.round(state.zoom * 100)}%`;
    pages.go(number);
    pages.refresh();
  };
  const pick = h("input", { id: "pdf-page", type: "number", min: "1", max: String(entry.pages), value: "1", inputmode: "numeric", onchange: (event) => pages.go(Number(event.target.value) || 1) });
  const jump = (number) => {
    const page = Math.min(Math.max(1, number), entry.pages);
    pick.value = String(page);
    pages.go(page);
  };
  // 찾기는 지금 보이는 쪽(나란히면 원문과 번역 둘 다)에서 한다
  const find = findBar(pages, entry.pages, () => (state.mode === "both" ? ["en", "ko"] : [state.mode]), () => bar.getBoundingClientRect().bottom);
  const bar = h("div", { class: "pdf-bar" }, [
    h("div", { class: "field" }, [h("span", { text: "보기 방식" }), h("div", { class: "seg", role: "group", "aria-label": "보기 방식" }, modes)]),
    h("div", { class: "field" }, [h("span", { text: "배율" }), h("div", { class: "pdf-zooms" }, [
      h("button", { type: "button", class: "btn", "aria-label": "축소", text: "−", onclick: () => zoom(-1) }), zoomText,
      h("button", { type: "button", class: "btn", "aria-label": "확대", text: "+", onclick: () => zoom(1) })])]),
    h("label", { class: "field", for: "pdf-page" }, [h("span", { text: "쪽" }), h("span", { class: "pdf-pick" }, [pick, h("span", { text: `/ ${count(entry.pages)}` })])]),
    // 좁은 화면에서는 이 단추로 찾기 칸을 펼친다
    h("button", { type: "button", class: "btn pdf-find-toggle", "aria-label": "문서 내 검색", "aria-expanded": "false", onclick: (event) => {
      const opened = bar.toggleAttribute("data-find");
      event.currentTarget.setAttribute("aria-expanded", String(opened));
      place();
      if (opened) find.focus();
    } }, icon("search", 18)),
    find.node,
  ]);

  fill(main,
    band(act.name, `${act.official || ""}${act.official ? ", " : ""}${count(entry.pages)}쪽`, groupTabs("laws")),
    h("p", { class: "crumbs" }, [h("a", { href: "#laws", text: "규정 원문" }), h("span", { text: "›" }), h("a", { href: `#law-${id}`, text: act.name }), h("span", { text: "›" }), h("span", { text: TITLE })]),
    h("div", { class: "law-note" }, [
      outdated(act.state) ? stateLine(act.state, acts) : null,
      h("p", { text: NOTE }),
      partNote(entry),
      h("p", { text: USE }),
      h("p", { class: "law-note-links" }, [
        h("a", { href: `#law-${id}`, text: "본문으로 보기(문단별 원문과 번역)" }),
        h("a", { href: address(entry.en), target: "_blank", rel: "noopener nofollow", text: `원문 PDF 열기(${bytes(entry.enBytes)})` }),
        h("a", { href: address(entry.ko), target: "_blank", rel: "noopener nofollow", text: `번역 PDF 열기(${bytes(entry.koBytes)})` }),
        entry.origin ? h("a", { href: entry.origin, target: "_blank", rel: "noopener nofollow", text: "EUR-Lex의 원문 PDF" }) : null,
      ]),
    ]),
    bar, failed, frame,
  );
  for (const link of main.querySelectorAll(".law-note-links a[target]")) link.append(outMark(14));

  let waiting = 0;
  const onScroll = () => {
    if (waiting) return;
    waiting = requestAnimationFrame(() => {
      waiting = 0;
      if (document.activeElement !== pick) pick.value = String(pages.page(bar.getBoundingClientRect().bottom + 8));
    });
  };
  // 도구 줄은 사이트 머리 아래에 붙어 있고, 쪽으로 옮겨 갈 때는 그 아래에서 멈춘다
  const place = () => {
    const head = document.querySelector(".site-head");
    const top = head ? head.offsetHeight : 0;
    bar.style.top = `${top + 6}px`;
    frame.style.setProperty("--pdf-top", `${top + bar.offsetHeight + 18}px`);
  };
  place();
  let resized = 0;
  const onResize = () => { clearTimeout(resized); resized = setTimeout(() => { place(); pages.refresh(); }, 200); };
  const onLeave = () => { if (!location.hash.startsWith(`#pdf-${id}`)) close(); };
  // Ctrl+F(맥은 ⌘F)는 이 화면의 찾기 칸으로 간다. 찾기 칸에서 한 번 더 누르면 브라우저의 찾기가 열린다.
  const onKey = (event) => {
    if ((event.ctrlKey || event.metaKey) && !event.altKey && event.key.toLowerCase() === "f" && document.activeElement !== bar.querySelector("#pdf-find")) {
      event.preventDefault();
      if (!bar.hasAttribute("data-find")) { bar.setAttribute("data-find", ""); place(); }
      find.focus();
    }
  };
  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onResize);
  window.addEventListener("hashchange", onLeave);
  window.addEventListener("keydown", onKey);
  open = { pages, find, onScroll, onResize, onLeave, onKey };

  const first = /^p(\d+)$/.exec(at);
  if (first) {
    // 화면 위쪽이 마저 그려지면 쪽이 밀리므로, 그사이에 스크롤하지 않았으면 한 번 더 맞춘다
    setTimeout(() => {
      jump(Number(first[1]));
      const from = window.scrollY;
      setTimeout(() => { if (open && open.pages === pages && Math.abs(window.scrollY - from) < 4) jump(Number(first[1])); }, 500);
    }, 0);
  }
  return `${act.name} ${TITLE}`;
}
