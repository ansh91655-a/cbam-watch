// 품목 코드 조회의 '부속서 I의 대상 품목': 부문마다 한 줄인 표. CN 코드는 바로 보이고, 영문 품목명은 그 칸 안에서 펼쳐 본다.
import { SECTOR } from "../../cn/names.js";
import { gasText, scopeOf } from "../../sector/facts.js";
import { h, safeLink, table } from "../../ui/dom.js";
import { stackable } from "../../ui/stack.js";

// 정해 둔 차례대로 놓고, 법령에 새 부문이 생기면 그 뒤에 이어 놓는다.
function sectorsOf(entries) {
  const known = Object.keys(SECTOR);
  const present = [...new Set(entries.map((entry) => entry.sector))];
  return [...known.filter((sector) => present.includes(sector)), ...present.filter((sector) => !known.includes(sector))];
}

// 그 부문의 품목들이 가진 값: 모두 같으면 그대로, 섞여 있으면 값마다 개수를 적는다
function shared(entries, say) {
  const tally = new Map();
  for (const entry of entries) tally.set(say(entry), (tally.get(say(entry)) || 0) + 1);
  const rows = [...tally].sort((a, b) => b[1] - a[1]);
  return rows.map(([text, size]) => h("p", {}, [h("span", { text }), rows.length > 1 ? h("span", { class: "annex-n", text: ` ${size}개` }) : null]));
}

const codeLink = (entry) => h("a", { class: "cn-code", href: `#cn-${entry.codes[0]}`, text: entry.shown });

const named = (entry) => h("li", {}, [codeLink(entry), h("span", { lang: "en", text: entry.text }),
  entry.except && entry.except.length ? h("span", { class: "count", text: `제외 ${entry.except.length}개` }) : null]);

function codes(entries, name) {
  if (entries.length === 1) return h("p", { class: "annex-codes" }, [codeLink(entries[0]), h("span", { lang: "en", text: entries[0].text })]);
  return [
    h("p", { class: "annex-codes" }, entries.map(codeLink)),
    h("details", { class: "annex-names" }, [h("summary", { "aria-label": `${name} 품목명 보기`, text: "품목명 보기" }), h("ul", { class: "cn-list" }, entries.map(named))]),
  ];
}

function row(sector, entries) {
  const name = SECTOR[sector] || sector;
  return h("tr", {}, [
    h("td", { text: name }),
    h("td", {}, codes(entries, name)),
    h("td", {}, shared(entries, (entry) => gasText(entry.gases))),
    h("td", {}, shared(entries, scopeOf)),
    h("td", { class: "num", text: `${entries.length}개` }),
  ]);
}

export function annex(book) {
  const rows = sectorsOf(book.current).map((sector) => row(sector, book.current.filter((entry) => entry.sector === sector)));
  const list = stackable(table(["부문", "CN 코드", "온실가스", "산정 범위", { text: "항목", num: true }], rows, "부속서 I의 대상 품목"));
  list.classList.add("annex");
  return h("section", { class: "stack", "aria-labelledby": "h-cn-list" }, [
    h("div", { class: "sec-head" }, [h("h2", { id: "h-cn-list", text: "부속서 I의 대상 품목" }), safeLink(book.law.url, "법령 원문 열기")]),
    list,
    h("p", { class: "count", text: `목록 기준일 ${book.asOf}. ${book.law.name}` }),
  ]);
}
