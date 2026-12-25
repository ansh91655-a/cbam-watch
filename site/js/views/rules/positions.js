// 규제 화면의 '기관별 입장 비교'(입장 자료가 있는 규제만).
import { adopted } from "../../cn/stage.js";
import { h, safeLink, table } from "../../ui/dom.js";
import { day, keepWhole } from "../../ui/format.js";
import { outMark } from "../../ui/outmark.js";
import { stackable } from "../../ui/stack.js";

// 기관별 입장 비교표. 입법 중인 규제에서, 기관마다 낸 안이 쟁점별로 어떻게 다른지 보여 준다. 빈칸은 그 문서에서 확인하지 못한 것이다.
// 기관들이 합의한 문안이 있으면 그 칸(agreed)을 맨 앞에 놓고 바탕을 달리한다.
export function positions(rule) {
  const book = rule.positions;
  if (!book || !Array.isArray(book.rows) || !book.rows.length) return null;
  const final = book.parties.find((party) => party.agreed);
  const title = final ? "합의 문안과 기관별 입장 비교" : "기관별 입장 비교";
  const rows = book.rows.map((row) => h("tr", {}, [
    h("th", { scope: "row", text: row.topic }),
    ...book.parties.map((party) => {
      const text = (row[party.key] || {}).text || "";
      return h("td", { class: text ? (party.agreed ? "agreed" : null) : "blank", text: keepWhole(text) || "확인된 내용 없음" });
    }),
  ]));
  const wrap = stackable(table(["쟁점", ...book.parties.map((party) => party.name)], rows, title));
  wrap.classList.add("pos-table");
  const sources = h("ul", { class: "pos-sources" }, book.parties.map((party) => {
    const link = safeLink(party.link, party.source);
    if (link) link.append(outMark());
    return h("li", {}, [h("strong", { text: party.name }), h("time", { datetime: party.date, text: day(party.date) }), link]);
  }));
  // 표를 만들 때 함께 참고한 문서(예: 기관 간 협상용 대조 문서)
  for (const extra of book.also || []) {
    const link = safeLink(extra.link, extra.text);
    if (!link) continue;
    link.append(outMark());
    sources.append(h("li", {}, [h("strong", { text: "함께 참고한 문서" }), extra.date ? h("time", { datetime: extra.date, text: day(extra.date) }) : null, link]));
  }
  // 규제가 채택 단계에 들어가면 이 표는 지난 이야기가 된다. 그때는 협상 전의 기록이라고 스스로 밝힌다.
  const past = adopted(rule);
  return h("section", { class: "stack pos-wide", "aria-labelledby": "h-pos" }, [
    h("div", { class: "sec-head" }, [h("h2", { id: "h-pos", text: past ? (final ? `${title}(채택 전 기록)` : `${title}(협상 전 기록)`) : title }), h("span", { class: "count", text: `${day(book.asOf)} 기준` })]),
    past ? h("p", { class: "pos-past", text: `이 규제는 현재 '${rule.stage}' 단계입니다. 아래 표는 ${final ? "채택 전의 합의 문안과 협상 전 각 기관의 안을" : "협상 전 각 기관의 안을"} 기록한 것으로, 최종 법령의 내용과 다를 수 있습니다.` }) : null,
    wrap,
    sources,
    h("p", { class: "pos-note", text: book.note }),
  ]);
}
