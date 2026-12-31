// 규제 화면의 연혁: 최신 몇 줄만 펼쳐 두고, 그 앞의 일은 접어 둔다.
import { h, safeLink } from "../../ui/dom.js";
import { koreanDate } from "../../ui/format.js";
import { outMark } from "../../ui/outmark.js";

const FEW = 4;

function line(event) {
  const source = safeLink(event.link, event.source);
  if (source) source.append(outMark(14));
  return h("li", { "data-press": event.press ? "true" : null }, [
    h("time", { datetime: event.date, text: koreanDate(event.date) || event.date }),
    h("p", { text: event.text }),
    h("p", { class: "tl-src ref-links" }, [event.press ? h("span", { class: "tl-press", text: "언론 보도" }) : null, source]),
  ]);
}

export function history(rule) {
  const rows = [...rule.timeline].reverse();
  const cut = rows.length > FEW + 1 ? FEW : rows.length;   // 한 줄만 접히지 않게 한다
  const older = rows.slice(cut);
  return h("section", { class: "stack", "aria-labelledby": "h-tl" }, [
    h("div", { class: "sec-head" }, [h("h2", { id: "h-tl", text: "연혁" }), h("span", { class: "count", text: `${rows.length}건, 최신순` })]),
    h("ol", { class: "tl" }, rows.slice(0, cut).map(line)),
    older.length ? h("details", { class: "more-fold" }, [h("summary", { text: `이전 연혁 ${older.length}건` }), h("ol", { class: "tl" }, older.map(line))]) : null,
  ]);
}
