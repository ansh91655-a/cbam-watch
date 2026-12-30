// 용어집. 영문, 약어, 국문 어느 쪽으로도 찾고, 분류를 골라 볼 수 있다. 한 번에 60건씩 보여 준다.
// 찾는 셈은 terms/find.js, 한 줄의 짜임은 terms/row.js에 있다.
// #terms-찾는 말로 오면 그 말로 걸러 보여 준다(사이트 검색의 결과가 이 주소로 보낸다).
import * as data from "../data.js";
import { figureSection } from "../figure/section.js";
import { readTerm } from "../laws/refs.js";
import { rename } from "../router.js";
import { categories, find } from "../terms/find.js";
import { band } from "../ui/band.js";
import { empty, fill, h, table } from "../ui/dom.js";
import { select } from "../ui/select.js";
import { decode } from "../ui/sitesearch.js";
import { stackable } from "../ui/stack.js";
import { groupTabs } from "../ui/tabs.js";
import { unloaded } from "../ui/unloaded.js";
import { termRow } from "./terms/row.js";

const PAGE = 60;

export async function render(main, arg) {
  const [terms, refs] = await Promise.all([data.terms(), data.refs(), data.figures()]);
  const head = band("용어집", "이 사이트가 사용하는 CBAM 용어의 국문 표기 기준입니다. 정부와 공공기관의 국문 자료에서 확인된 표기만 수록합니다.", groupTabs("terms"), "terms");
  if (data.missed("terms")) {
    fill(main, head, unloaded("용어집을"));
    return "";
  }
  const state = { text: decode(arg).trim(), category: "", shown: PAGE };
  const holder = h("div", {});
  const count = h("p", { class: "count", role: "status" });
  const more = h("button", { class: "btn", type: "button", onclick: () => { state.shown += PAGE; draw(); } });
  const map = figureSection("h-term-map", "주요 용어의 관계", "certificates.sum", { lead: "제출할 인증서 수를 정하는 값들이 서로 어떻게 이어지는지를 나타냅니다." });
  // 다른 화면으로 옮겨 가기 전에 찾던 말을 주소에 남긴다(뒤로 가기로 돌아오면 그 말로 걸러 보인다)
  holder.addEventListener("click", (event) => { if (event.target.closest("a[href^='#']")) rename(state.text.trim() ? `#terms-${encodeURIComponent(state.text.trim())}` : "#terms"); });
  const change = (key) => (event) => { state[key] = event.target.value; state.shown = PAGE; draw(); };

  function draw() {
    const found = find(terms, state.text, state.category);
    count.textContent = `${found.length}건`;
    map.hidden = Boolean(state.text || state.category);   // 찾거나 고르는 동안에는 결과부터 보이게 그림을 뺀다
    holder.replaceChildren(found.length
      ? stackable(table(["국문 표기", "영문", "설명", "쓰인 곳"], found.slice(0, state.shown).map((term) => termRow(term, refs.terms[term.en], readTerm(refs, term))), "용어 목록"))
      : empty("검색 결과가 없습니다. 다른 검색어로 다시 시도해 주세요."));
    holder.firstElementChild.classList.add("term-table");
    more.hidden = found.length <= state.shown;
    more.textContent = `더 보기 (남은 ${found.length - state.shown}건)`;
  }

  fill(main,
    head,
    h("div", { class: "filters" }, [
      h("label", { class: "field field-grow", for: "term-q" }, [h("span", { text: "검색" }), h("input", { id: "term-q", type: "search", value: state.text, placeholder: "예: embedded emissions, 내재배출량", oninput: change("text") })]),
      select("term-category", "분류", categories(terms).map((one) => ({ value: one.name, text: `${one.name} (${one.size})` })), change("category")),
      count,
    ]),
    map,
    holder,
    h("p", {}, more),
  );
  draw();
  const picked = terms.find((term) => term.en === state.text);  // 다른 화면에서 용어 하나를 가리켜 온 주소
  return picked ? `용어집: ${picked.ko}` : "";
}
