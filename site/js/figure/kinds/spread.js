// 기본값의 분포: 묶음마다 한 줄이고, 점 하나가 품목 하나다. 값은 사이트를 만들 때 이행규정의 표에서 뽑아 둔 것이다(data/spread.json).
import * as data from "../../data.js";
import { h } from "../../ui/dom.js";
import { count, keepWhole } from "../../ui/format.js";

const LANES = 5;    // 점이 겹쳐 보이지 않게 위아래로 나누는 줄의 수
const value = (number) => Number(number).toLocaleString("ko-KR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

function strip(row, top) {
  const at = (number) => `${Math.round((number / top) * 1000) / 10}%`;
  const [low, middle, high] = [row.values[0], row.middle, row.values[row.values.length - 1]];
  return h("li", {}, [
    h("span", { class: "fig-spread-name" }, [
      row.href ? h("a", { href: row.href }, h("strong", { text: keepWhole(row.name) })) : h("strong", { text: keepWhole(row.name) }),
      h("span", { class: "fig-text", text: `${count(row.values.length)}개 품목` }),
    ]),
    h("span", { class: "fig-spread-track", "aria-hidden": "true" }, [
      ...row.values.map((number, order) => h("i", { style: `left:${at(number)};--lane:${row.values.length > 1 ? order % LANES : (LANES - 1) / 2}` })),
      row.values.length > 1 ? h("span", { class: "fig-spread-mid", style: `left:${at(middle)}` }) : null,
    ]),
    h("span", { class: "fig-spread-value" }, row.values.length > 1
      ? [h("b", { text: value(middle) }), h("small", { text: `${value(low)}~${value(high)}` })]
      : h("b", { text: value(middle) })),
  ]);
}

export function spread(figure) {
  const holder = h("div", { class: "fig-spread" });
  data.spread().then((book) => {
    const rows = ((book && book.rows) || []).filter((row) => row.origin === figure.origin && (figure.sector ? row.sector === figure.sector && row.level === "group" : row.level === "sector"));
    if (!rows.length) return;
    const most = Math.max(...rows.map((row) => row.values[row.values.length - 1]));
    const top = most * 1.02;
    holder.append(
      h("p", { class: "fig-spread-head", "aria-hidden": "true" }, [h("span", { text: "품목" }), h("span", { class: "fig-spread-scale" }, [h("span", { text: "0" }), h("span", { text: value(most) })]), h("span", { text: `중앙값(${book.unit})` })]),
      h("ol", {}, rows.map((row) => strip(row, top))),
    );
  }).catch(() => {});
  return holder;
}
