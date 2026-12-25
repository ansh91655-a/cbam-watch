// 첫 화면의 '인증서 가격 추세': 가장 최근 가격, 추세 그림, 최근 기간의 가격과 게시일(넓은 화면에서만), 다음 가격이 게시될 날.
import { priceChart } from "../../ui/chart.js";
import { h } from "../../ui/dom.js";
import { countdown, koreanDate, price, signed, today } from "../../ui/format.js";
import { panelHead } from "./panelhead.js";

const RECENT = 3;

// 최근 기간의 가격과 게시일. 새것이 위에 온다. 폰에서는 그림의 수치로 갈음한다(home-panels.css)
function recentRows(rows, unit) {
  return h("ul", { class: "price-rows" }, rows.slice(-RECENT).reverse().map((row) => h("li", {}, [
    h("span", { text: row.label }),
    h("b", { text: `${price(row.value)} ${unit}` }),
    row.published ? h("span", { text: `${koreanDate(row.published)} 게시` }) : null,
  ])));
}

function nextNote(book) {
  const next = (book.upcoming || []).find((row) => row.published && row.published >= today());
  if (!next) return null;
  return h("p", { class: "price-next" }, [
    h("span", { text: "다음 게시" }),
    h("b", { text: `${koreanDate(next.published)}` }),
    h("span", { text: `${next.label} 가격, ${countdown(next.published)}` }),
  ]);
}

export function pricePanel(book) {
  const rows = book.prices || [];
  if (rows.length < 2) return null;
  const latest = rows[rows.length - 1];
  const before = rows[rows.length - 2];
  const unit = book.unit || "유로";
  return h("section", { class: "panel b-5", "aria-labelledby": "h-price" }, [
    panelHead("h-price", "trend", "인증서 가격 추세", "#price", "가격표 보기"),
    h("p", { class: "panel-fig" }, [
      h("b", { text: price(latest.value), "data-count": "", "data-count-from": before.value }),
      h("small", { text: `${unit}, ${latest.label}` }),
      h("span", { class: "delta", text: `직전 대비 ${signed(latest.value - before.value)}` }),
    ]),
    priceChart(rows, unit),
    recentRows(rows, unit),
    nextNote(book),
  ]);
}
