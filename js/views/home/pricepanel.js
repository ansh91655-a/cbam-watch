// 첫 화면의 '인증서 가격': 왼쪽에 가장 최근 가격과 최근 기간의 가격, 다음 가격이 게시될 날, 오른쪽에 추세 그림.
import { priceChart } from "../../ui/chart.js";
import { h } from "../../ui/dom.js";
import { countdown, koreanDate, price, signed, today } from "../../ui/format.js";
import { section } from "./section.js";

const RECENT = 3;

// 최근 기간의 가격과 게시일. 새것이 위에 온다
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
  return h("p", { class: "price-next" }, [h("span", { text: `${next.label} 가격` }), h("b", { text: `${koreanDate(next.published)} 게시 예정` }), h("span", { text: countdown(next.published) })]);
}

export function pricePanel(book) {
  const rows = book.prices || [];
  if (rows.length < 2) return null;
  const latest = rows[rows.length - 1];
  const change = latest.value - rows[rows.length - 2].value;
  const unit = book.unit || "유로";
  return section("price", { id: "h-price", title: "인증서 가격", href: "#price", more: "가격표 보기" }, [
    h("div", { class: "price-cols" }, [
      h("div", { class: "price-now" }, [
        h("p", { class: "price-label", text: `${latest.label} CBAM 인증서 가격` }),
        h("p", { class: "price-fig" }, [h("b", { text: price(latest.value) }), h("span", { text: unit })]),
        h("p", { class: "price-per", text: "인증서 1개(내재배출량 1tCO2e) 기준" }),
        h("p", { class: "price-change", "data-dir": change > 0 ? "up" : change < 0 ? "down" : null, text: `직전 기간 대비 ${signed(change)}` }),
        recentRows(rows, unit),
        nextNote(book),
      ]),
      priceChart(rows, unit),
    ]),
  ]);
}
