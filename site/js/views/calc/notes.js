// 계산 근거와 가정. 글은 자료(data/calc.json)에서 오고, 글마다 근거가 된 법령의 원문을 가리킨다.
import { h, safeLink } from "../../ui/dom.js";
import { outMark } from "../../ui/outmark.js";

export function sourceLink(source) {
  const link = safeLink(source.url, source.text);
  if (link) link.append(outMark());
  return link || h("span", { text: source.text });
}

// 근거와 가정의 판. formula: { text, sources }(셈의 식. 식이 없는 화면은 적지 않는다), items: [{ text, sources, links(사이트 안의 링크) }], foot: 맨 아래의 글. EU와 영국의 비용 추정, 국가별 기본값 비교가 함께 쓴다.
export function notesPanel(id, { formula, items, foot }) {
  return h("section", { class: "panel calc-notes", "aria-labelledby": id }, [
    h("h2", { id, text: "계산 근거와 가정" }),
    formula ? h("p", { class: "calc-formula" }, [h("span", { text: formula.text }), ...formula.sources.map(sourceLink)]) : null,
    h("ul", {}, items.map((item) => h("li", {}, [h("span", { text: item.text }), ...item.sources.map(sourceLink), ...(item.links || []).map((link) => h("a", link))]))),
    h("p", { class: "count", text: foot }),
  ]);
}

export function notes(book, factorBook) {
  const factor = { text: "CBAM 계수는 현행 지침과 개정안 중에서 선택할 수 있습니다. 개정안은 심의 중이므로 변경될 수 있습니다.",
    sources: factorBook.paths.map((path) => path.source), links: [{ href: "#rules-ets-review", text: "두 값 비교 그래프 보기" }] };
  return notesPanel("h-calc-notes", { formula: book.formula, items: [...book.notes, factor],
    foot: `자료 기준일 ${book.asOf}. 품목 ${book.goods.length}개의 CBAM 벤치마크와 기본값은 법령의 표를 따르며, 품목명은 법령의 영문 표기를 그대로 사용합니다.` });
}
