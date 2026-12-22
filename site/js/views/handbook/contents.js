// 해설서의 차례: 알아 둘 점 한 줄, 장의 목록, 용어로 찾아보기.
import { h } from "../../ui/dom.js";
import { count, koreanDate } from "../../ui/format.js";
import { icon } from "../../ui/icons.js";

// 어디에서나 같은 한 줄: 무엇을 풀어 쓴 글이고 어디까지 믿을 수 있는지
export function notice(book) {
  return h("p", { class: "hb-note" }, [
    icon("limits", 16),
    h("span", { text: `법령과 EU 집행위원회 안내 자료를 바탕으로 작성한 비공식 해설입니다. 법적 효력은 원문에만 있으므로, 절마다 연결된 조문에서 확인해 주세요.${book.asOf ? ` ${koreanDate(book.asOf)} 기준입니다.` : ""}` }),
  ]);
}

// 다른 제도를 다루는 장(scope가 있는 장: 영국 CBAM)은 EU CBAM의 장들 아래에 한 줄을 다 써서 놓는다(data-apart).
function chapterCard(chapter, at) {
  return h("li", { "data-apart": chapter.scope ? "true" : null }, h("a", { class: "hb-card", href: `#handbook-${chapter.id}` }, [
    h("span", { class: "hb-no", "aria-hidden": "true", text: String(at + 1) }),
    h("span", { class: "hb-card-text" }, [
      h("h3", {}, [h("span", { class: "sr", text: `${at + 1}장 ` }), chapter.title]),
      h("p", { text: chapter.lead }),
      h("span", { class: "count", text: `절 ${count(chapter.sections.length)}개` }),
    ]),
  ]));
}

const termChips = (terms) => h("div", { class: "chips hb-term-chips" }, [...terms].sort((a, b) => a.ko.localeCompare(b.ko, "ko")).map((term) =>
  h("a", { class: "chip", href: `#handbook-${term.chapter}.${term.section}` }, [h("span", { text: term.ko }), term.abbr ? h("small", { lang: "en", text: term.abbr }) : null])));

// 용어로 찾아보기: 해설서가 풀이한 용어를 누르면 그 용어를 풀이한 절로 간다.
// 다른 제도를 다루는 장(scope가 있는 장: 영국 CBAM)의 용어는 그 장의 이름 아래에 따로 모은다(같은 낱말이라도 제도마다 뜻이 다르다).
function termIndex(book) {
  const terms = book.terms || [];
  if (!terms.length) return null;
  const own = terms.filter((term) => !term.scope);
  const others = book.chapters.filter((chapter) => chapter.scope)
    .map((chapter) => ({ chapter, terms: terms.filter((term) => term.scope === chapter.scope) })).filter((group) => group.terms.length);
  return h("section", { class: "stack", "aria-labelledby": "h-hb-terms" }, [
    h("div", { class: "sec-head" }, [h("h2", { id: "h-hb-terms", text: "용어로 찾아보기" }), h("a", { href: "#terms", text: "용어집 모두 보기" })]),
    h("p", { class: "sec-lead", text: "용어를 선택하면 해당 용어를 설명한 절로 이동합니다." }),
    own.length ? termChips(own) : null,
    ...others.flatMap((group) => [h("h3", { class: "hb-term-group", text: `${group.chapter.title}의 용어` }), termChips(group.terms)]),
  ]);
}

// missing: 주소가 가리킨 장이 없을 때 그렇다고 알린다.
export function contents(book, missing) {
  return [
    notice(book),
    missing ? h("p", { class: "empty", text: "요청한 장을 찾을 수 없습니다. 아래 목차에서 선택해 주세요." }) : null,
    h("section", { class: "stack", "aria-labelledby": "h-hb-chapters" }, [
      h("div", { class: "sec-head" }, [h("h2", { id: "h-hb-chapters", text: "목차" }), h("span", { class: "count", text: `${count(book.chapters.length)}개 장` }),
        h("a", { href: "#handbook-all", text: "전체 보기(인쇄용)" })]),
      h("ol", { class: "hb-chapters" }, book.chapters.map(chapterCard)),
    ]),
    termIndex(book),
  ];
}
