// EU 공식 질의응답. EU 집행위원회가 낸 질의응답을 역할과 주제의 표에서 골라 한 줄 답으로 훑고, 누르면 답의 전문(비공식 국문 번역과 영문)을 읽는다.
// 자료는 data/qa.json(tools/publish/qa.py가 만든다)이고, 전문은 규정 원문의 자료에서 질문을 펼칠 때 읽는다.
// 주소: #qa, #qa-<역할>.<장>.<부문>, #qa-q<질문 번호>(그 질문을 펼친다). 고르는 셈은 qa/find.js, 표는 views/qa/matrix.js, 질문 한 줄은 views/qa/item.js에 있다.
import * as data from "../data.js";
import { ALL, hrefOf, pick, placeOf, sizeOf, starters } from "../qa/find.js";
import { rename } from "../router.js";
import { band } from "../ui/band.js";
import { empty, fill, h } from "../ui/dom.js";
import { count as number, day } from "../ui/format.js";
import { select } from "../ui/select.js";
import { groupTabs } from "../ui/tabs.js";
import { unloaded } from "../ui/unloaded.js";
import { questionRow } from "./qa/item.js";
import { matrixTable } from "./qa/matrix.js";

const TITLE = "EU 공식 질의응답";
const WAIT_MS = 180;   // 글자를 치는 동안에는 기다렸다가 고친다

// 답의 전문: {질문의 번호: 글}. 찾는 말을 처음 넣을 때 읽는다
async function bodiesOf() {
  const act = await data.law("qa");
  return Object.fromEntries(((act || {}).parts || []).map((part) => [part.id.replace(/^sec-/, ""), part.blocks.flat().join(" ")]));
}

const calm = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

export async function render(main, arg) {
  const [book, refs] = await Promise.all([data.qa(), data.refs()]);
  if (!book.size) {
    fill(main, band(TITLE, "", groupTabs("qa"), "qa"), unloaded("질의응답을"));
    return TITLE;
  }
  const place = placeOf(arg, book);
  const asked = place.question;
  const left = (!asked && window.history.state && window.history.state.qa) || {};   // 다른 화면에 갔다가 뒤로 돌아온 것이면 보던 찾는 말과 '모두 보기'를 이어 간다
  const state = { ...place, question: "", all: Boolean(left.all), text: left.text || "", bodies: left.text ? await bodiesOf() : {} };
  if (asked) state.section = book.sections.find((section) => section.items.some((item) => item.id === asked)).key;   // 질문 하나를 가리킨 주소: 그 장을 펼쳐 놓는다

  const table = h("div", { class: "qa-table" });
  const title = h("h2", { id: "h-qa-list", tabindex: "-1" });
  const size = h("span", { class: "count", role: "status" });
  const clear = h("button", { type: "button", class: "linklike", text: "선택 해제", onclick: () => { sector.querySelector("select").value = ""; input.value = ""; choose({ ...ALL, text: "", all: false }); } });
  const list = h("div", { class: "qa-list" });
  const everything = h("button", { type: "button", class: "btn", text: `질문 ${number(book.size)}개 모두 보기`, onclick: () => choose({ all: true }, true) });

  const nameOf = (rows, key) => (rows.find((one) => one.key === key) || {}).name;

  function headline() {
    const names = [nameOf(book.roles, state.role), nameOf(book.sections, state.section), nameOf(book.sectors, state.sector)].filter(Boolean);
    if (state.text.trim()) names.push(`‘${state.text.trim()}’`);
    return names.join(" · ") || (state.all ? "모든 질문" : "처음 확인할 질문");
  }

  const rowOf = (item, open = false) => questionRow(item, { book, refs, open });

  function draw() {
    const chosen = Boolean(state.role || state.section || state.sector || state.text.trim() || state.all);
    const sections = chosen ? pick(book, state, state.text, state.bodies) : [];
    title.textContent = headline();
    size.textContent = `${number(chosen ? sizeOf(sections) : starters(book).length)}개`;
    clear.hidden = !chosen;
    everything.hidden = chosen;
    fill(table, matrixTable(book, state, choose));
    if (!chosen) fill(list, h("ol", { class: "qa-rows" }, starters(book).map((item) => rowOf(item))));
    else if (!sections.length) fill(list, empty("조건에 맞는 질문이 없습니다. 부문이나 단어를 바꾸거나 선택을 해제해 주세요."));
    else {
      const only = state.section && !state.text.trim() && !state.role && !state.sector;   // 장 하나만 골랐으면 그 이름이 위의 제목에 이미 있다
      fill(list, sections.map((section) => h("section", { class: "qa-part", "aria-labelledby": `h-qa-${section.key}` }, [
        h("h3", { class: "qa-part-name", id: `h-qa-${section.key}`, hidden: only || null }, [h("span", { class: "qa-part-no", text: section.no }), h("span", { text: section.name }), h("span", { class: "count", text: `${number(section.items.length)}개` })]),
        h("ol", { class: "qa-rows" }, section.items.map((item) => rowOf(item, item.id === asked))),
      ])));
    }
  }

  // 이 화면의 주소와 찾는 말을 방문 기록에 남긴다(뒤로 가기로 돌아왔을 때 이어서 보게)
  function keep() {
    rename(hrefOf({ ...state, question: "" }));
    window.history.replaceState({ qa: { text: state.text, all: state.all } }, "");
  }

  // 표나 고르는 칸에서 고른 것을 반영한다. 목록의 머리가 화면 밖이나 아래쪽에 있으면 그리로 옮긴다
  function choose(change, move = false) {
    Object.assign(state, change);
    if (change.all === undefined && (change.role !== undefined || change.section !== undefined || change.sector !== undefined)) state.all = false;
    keep();
    document.title = `${TITLE} - CBAM 규제동향`;   // 질문 하나를 가리킨 주소로 들어왔으면 그 질문이 제목으로 남아 있다
    draw();
    const top = title.getBoundingClientRect().top;
    if (move && (top < 0 || top > window.innerHeight * 0.6)) title.scrollIntoView({ block: "start", behavior: calm() ? "auto" : "smooth" });
    if (document.activeElement === document.body || document.activeElement.hidden) title.focus({ preventScroll: true });   // 누른 단추가 사라졌으면 초점을 목록의 머리로 옮긴다
  }

  // 찾는 말은 답의 전문에서도 찾는다. 전문은 처음 찾을 때 한 번 읽는다
  let timer = null;
  async function search(event) {
    state.text = event.target.value;
    clearTimeout(timer);
    timer = setTimeout(() => { if (!list.isConnected) return; keep(); draw(); }, WAIT_MS);   // 그 사이에 다른 화면으로 갔으면 그 화면의 주소를 건드리지 않는다
    if (Object.keys(state.bodies).length) return;
    state.bodies = await bodiesOf();
    if (state.text.trim() && list.isConnected) draw();
  }
  const input = h("input", { id: "qa-q", type: "search", placeholder: "예: 중고 제품, 전구물질, 원산지", autocomplete: "off", value: state.text, oninput: search });
  const sizes = Object.fromEntries(book.sectors.map((one) => [one.key, sizeOf(pick(book, { ...ALL, sector: one.key }))]));
  const sector = select("qa-sector", "부문", book.sectors.filter((one) => sizes[one.key]).map((one) => ({ value: one.key, text: `${one.name} (${sizes[one.key]})` })), (event) => choose({ sector: event.target.value }), state.sector);

  fill(main,
    band(TITLE, `EU 집행위원회가 공개한 CBAM 질의응답 ${number(book.size)}개를 역할과 주제로 찾습니다.${book.updated ? ` ${day(book.updated)} 업데이트 기준입니다.` : ""}`, groupTabs("qa"), "qa"),
    h("section", { class: "qa-finder", "aria-labelledby": "h-qa-finder" }, [
      h("div", { class: "qa-pick" }, [
        h("h2", { id: "h-qa-finder", text: "역할과 주제로 찾기" }),
        h("p", { class: "qa-hint", text: "칸의 수는 질문의 수입니다. 칸을 선택하면 해당하는 질문만 표시됩니다." }),
        table,
      ]),
      h("div", { class: "qa-side" }, [
        h("label", { class: "field", for: "qa-q" }, [h("span", { text: "단어로 찾기" }), input]),
        sector,
        h("details", { class: "qa-roles", open: window.matchMedia("(min-width: 901px)").matches || null }, [
          h("summary", { text: "역할 설명" }),
          h("dl", {}, book.roles.map((role) => h("div", {}, [h("dt", { text: role.name }), h("dd", { text: role.about })]))),
        ]),
      ]),
    ]),
    h("section", { class: "qa-results", "aria-labelledby": "h-qa-list" }, [
      h("div", { class: "sec-head" }, [title, size, clear]),
      list,
      h("p", {}, everything),
    ]),
    h("p", { class: "qa-source" }, [
      h("span", { text: "질문 아래의 짧은 글은 집행위원회의 답변을 줄인 것이며, ‘함께 확인할 내용’은 관련 법령과 발표를 기준으로 덧붙인 것입니다. 법적 효력은 법령 원문에 있습니다. 답변 전문의 국문은 비공식 번역입니다. " }),
      h("a", { href: "#law-qa", text: "문서 전체를 원문과 나란히 보기" }),
    ]),
  );
  draw();
  if (asked) {
    setTimeout(() => {
      const row = document.getElementById(`qa-${asked}`);
      if (row) row.scrollIntoView({ block: "start", behavior: "auto" });
    }, 0);
    const item = book.sections.flatMap((section) => section.items).find((one) => one.id === asked);
    return `${TITLE}: ${item.q}`;
  }
  return "";
}
