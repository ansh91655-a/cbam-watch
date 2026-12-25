// 질문 한 줄: 번호, 질문, 한 줄 답. 누르면 답의 전문(국문, 영문)과 관련 자료를 펼친다. 전문은 처음 펼칠 때 규정 원문의 자료에서 읽는다.
import * as data from "../../data.js";
import { rows } from "../../laws/blocks.js";
import { linkedTo } from "../../laws/refs.js";
import { copyButton } from "../../ui/copy.js";
import { h } from "../../ui/dom.js";
import { linkedBlock } from "../law/linked.js";

const MODES = [["ko", "국문"], ["both", "원문·국문"]];

function modeButtons(body) {
  const buttons = MODES.map(([key, text]) => h("button", { type: "button", text, "aria-pressed": String(key === body.dataset.mode), onclick: () => {
    body.dataset.mode = key;
    buttons.forEach((button, at) => button.setAttribute("aria-pressed", String(MODES[at][0] === key)));
  } }));
  return h("div", { class: "seg", role: "group", "aria-label": "답변을 볼 언어" }, buttons);
}

async function answer(item, refs) {
  const act = await data.law("qa");
  const part = ((act || {}).parts || []).find((one) => one.id === `sec-${item.id}`);
  if (!part) return [h("p", { text: "답변을 불러오지 못했습니다." })];
  const body = h("div", { class: "law-body", "data-mode": "ko" }, h("div", { class: "law-text" }, rows(part, [])));
  const address = new URL(`#qa-q${item.id}`, document.baseURI).href;
  return [
    h("div", { class: "qa-tools" }, [h("b", { text: "답변 전문" }), modeButtons(body)]),
    h("p", { class: "qa-en", lang: "en", text: item.en }),
    body,
    linkedBlock(linkedTo(refs, "qa", part.id), "이 질문의 관련 자료"),
    h("p", { class: "qa-more" }, [h("a", { href: `#law-qa.${part.id}`, text: "문서에서 앞뒤와 함께 보기" }), copyButton(address, "이 질문의 주소 복사")]),
  ];
}

export function questionRow(item, { book, refs, open = false }) {
  const sectors = (item.sectors || []).map((key) => (book.sectors.find((one) => one.key === key) || {}).name).filter(Boolean);
  const later = item.later ? h("span", { class: "qa-later" }, [h("b", { text: "함께 확인할 내용" }), h("span", { text: item.later.text })]) : null;
  const inside = h("div", { class: "qa-body" }, item.later ? h("p", { class: "qa-rule" }, h("a", { href: item.later.href, text: `자세히 보기: ${item.later.name}` })) : null);
  const row = h("details", { class: "qa-item", open: open || null }, [
    h("summary", {}, [
      h("span", { class: "qa-no", text: item.no }),
      h("span", { class: "qa-main" }, [
        h("span", { class: "qa-q" }, [item.q, " ", sectors.length ? h("span", { class: "qa-sector", text: sectors.join(", ") }) : null]),
        item.short ? h("span", { class: "qa-short", text: item.short }) : null,
        later,
      ]),
    ]),
    inside,
  ]);
  let read = false;
  const load = async () => {
    if (!row.open || read) return;
    read = true;
    inside.append(...(await answer(item, refs)).filter(Boolean));
  };
  row.addEventListener("toggle", load);
  if (open) load();
  return h("li", { id: `qa-${item.id}` }, row);
}
