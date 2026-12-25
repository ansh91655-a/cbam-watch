// 용어집의 한 줄: 국문 표기, 영문과 약어, 설명, 쓰인 곳. 설명 아래에는 그 용어를 풀어 쓴 해설서의 절과 근거 조문을 적는다.
import { searchWord } from "../../terms/find.js";
import { h } from "../../ui/dom.js";
import { icon } from "../../ui/icons.js";
import { lawRefs } from "../../ui/lawrefs.js";
import { target } from "../../ui/sitesearch.js";

const line = (symbol, name, link) => h("p", { class: "ref-links" }, [h("span", { class: "ref-name" }, [icon(symbol, 14), h("span", { text: name })]), link]);

// 그 용어를 풀어 쓴 곳: 해설서의 절, 또는 입법 절차 화면의 그 자리(read.label이 있다)
function readLine(read) {
  if (!read) return null;
  const guide = Boolean(read.label);
  return line(guide ? "procedure" : "guide", read.label || "해설서", h("a", { href: read.href, text: guide ? `${read.title} 설명` : `${read.chapter}: ${read.title}` }));
}

function usedLink(term) {
  const word = searchWord(term);
  return word ? h("a", { class: "term-used", href: target(word), "aria-label": `‘${word}’ 쓰인 곳 검색`, title: `‘${word}’ 쓰인 곳 검색` }, [icon("search", 15), h("span", { text: "검색" })]) : null;
}

export function termRow(term, refs, read) {
  const links = [readLine(read), lawRefs(refs, "근거 조문")].filter(Boolean);
  return h("tr", {}, [
    h("td", {}, [h("strong", { text: term.ko }), term.alt ? h("span", { class: "count", text: ` (${term.alt})` }) : null]),
    h("td", { lang: "en" }, [h("span", { text: term.en }), term.abbr ? h("b", { class: "nb term-abbr", text: term.abbr }) : null]),   // 약어는 글자 사이에서 줄을 바꾸지 않는다
    h("td", {}, [
      term.note ? h("p", { text: term.note }) : null,
      links.length ? h("div", { class: "term-links" }, links) : null,
    ]),
    h("td", {}, usedLink(term)),
  ]);
}
