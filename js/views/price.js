// 인증서 가격. EU 집행위원회의 가격표를 프로그램이 그대로 읽어 그림과 표로 보여 준다.
// 2026년은 분기 가격, 2027년부터는 주간 가격이다. 가격이 늘어나면 기간을 골라 볼 수 있다.
// 해마다의 평균(탄소가격 차감의 기준가격을 정하는 값)은 price/means.js가 짓는다.
import * as data from "../data.js";
import { bookFigure } from "../figure/book.js";
import { figureSection } from "../figure/section.js";
import { priceChart } from "../ui/chart.js";
import { band } from "../ui/band.js";
import { delta } from "../ui/cells.js";
import { empty, fill, h, safeLink, table } from "../ui/dom.js";
import { countdown, koreanDate, price, signed, today } from "../ui/format.js";
import { lawRefs } from "../ui/lawrefs.js";
import { stackable } from "../ui/stack.js";
import { groupTabs } from "../ui/tabs.js";
import { meansSection } from "./price/means.js";

const RANGES = [["all", "전체", null], ["year", "최근 1년", 365], ["quarter", "최근 3개월", 92]];
const RANGE_FROM = 9; // 가격이 이만큼 쌓이면 기간 고르기를 보여 준다.
const TABLE_FOLD = 16; // 가격표의 줄이 이보다 많으면(주간 가격이 쌓이면) 최근 것만 보이고 나머지는 접어 둔다.
const TABLE_SHOWN = 12;
// 가격 산정 방법의 근거. 규정은 '종가의 평균'이라 적고 이행규정이 그 계산법을 정해, 사이트의 다른 화면(규제 요약)과 말이 달라 보이지 않게 둘을 잇는다.
const METHOD_REFS = [
  { act: "32023R0956", part: "art-21", label: "CBAM 규정 제21조" },
  { act: "32025R2548", part: "art-1", label: "이행규정 (EU) 2025/2548 제1조(2026년 분기 가격)" },
  { act: "32025R2548", part: "art-5", label: "제5조(2027년부터의 주간 가격)" },
  { act: "32025R2548", part: "art-8", label: "제8조(주간 가격의 게시)" },
];
const METHOD_NOTE = "CBAM 규정 제21조는 이 가격을 EU 배출권 '종가의 평균'으로 적습니다. 이행규정 (EU) 2025/2548은 경매의 최종 가격을 경매 낙찰가격으로 보고(전문 4), 경매마다 그 가격을 경매 물량으로 가중해 평균하도록 정했습니다(제1조(4), 제5조(3)).";

function within(rows, days) {
  if (!days) return rows;
  const from = new Date(Date.now() - days * 86400000).toISOString().slice(0, 10);
  const kept = rows.filter((row) => row.to >= from);
  return kept.length >= 2 ? kept : rows.slice(-2);
}

function stats(book) {
  const rows = book.prices;
  const latest = rows[rows.length - 1];
  const before = rows[rows.length - 2];
  const unit = book.unit || "유로";
  const change = before ? latest.value - before.value : null;
  const next = (book.upcoming || []).filter((row) => row.published && row.published >= today()).sort((a, b) => a.published.localeCompare(b.published))[0];
  return h("div", { class: "stats" }, [
    h("div", { class: "stat stat-hero" }, [
      h("span", { class: "stat-label", text: `${latest.label} 가격` }),
      h("span", { class: "stat-value" }, [h("span", { text: price(latest.value), "data-count": "", "data-count-from": before ? before.value : null }), h("small", { text: unit })]),
      h("span", { class: "stat-note", text: "인증서 1개(내재배출량 1tCO2e) 기준" }),
      latest.published ? h("span", { class: "stat-note", text: `${koreanDate(latest.published)} 게시` }) : null,
    ]),
    change === null ? null : h("div", { class: "stat" }, [
      h("span", { class: "stat-label", text: `${before.label} 대비` }),
      h("span", { class: "stat-value" }, [h("span", { text: signed(change), "data-count": "" }), h("small", { text: unit })]),
      h("span", { class: "stat-note", text: `${signed((change / before.value) * 100, 1)}%. 이 사이트가 계산한 값입니다.` }),
    ]),
    next ? h("div", { class: "stat" }, [
      h("span", { class: "stat-label", text: "다음 게시 예정" }),
      h("span", { class: "stat-value", text: countdown(next.published), "data-count": "" }),
      h("span", { class: "stat-note", text: `${koreanDate(next.published)}, ${next.label} 가격` }),
    ]) : null,
  ]);
}

// 가격표. 줄이 많으면 최근 것만 놓고 '이전 가격 더 보기'로 나머지를 편다.
function priceTable(rows, unit) {
  if (rows.length <= TABLE_FOLD) return priceRows(rows, rows.length, unit);
  const holder = h("div", { class: "stack" });
  const button = h("button", { type: "button", class: "btn", "aria-expanded": "false" });
  const draw = (open) => {
    button.setAttribute("aria-expanded", String(open));
    button.textContent = open ? "최근 가격만 보기" : `이전 가격 ${rows.length - TABLE_SHOWN}건 더 보기`;
    holder.replaceChildren(priceRows(rows, open ? rows.length : TABLE_SHOWN, unit), h("p", {}, button));
  };
  button.addEventListener("click", () => { draw(button.getAttribute("aria-expanded") !== "true"); button.focus(); });
  draw(false);
  return holder;
}

// 최근 것부터 shown개의 줄. '직전보다'는 접힌 줄과도 견준다.
function priceRows(rows, shown, unit) {
  const newest = [...rows].reverse();
  return stackable(table(["적용 기간", { text: "게시일", num: true }, { text: `가격(${unit})`, num: true }, { text: "직전 대비", num: true }], newest.slice(0, shown).map((row, index) => {
    const before = newest[index + 1];
    return h("tr", { class: index === 0 ? "row-now" : null }, [
      h("td", {}, [h("span", { text: row.label }), row.assumed ? h("span", { class: "count", text: "적용 기간은 게시일을 기준으로 추정했습니다." }) : null]),
      h("td", { class: "num", text: row.published || "" }),
      h("td", { class: "num" }, h("strong", { text: price(row.value) })),
      h("td", { class: "num" }, before ? delta(row.value - before.value, signed(row.value - before.value)) : null),
    ]);
  }), "기간별 CBAM 인증서 가격"));
}

export async function render(main) {
  const [book, site] = await Promise.all([data.prices(), data.site(), data.figures()]);
  const rows = book.prices || [];
  const source = book.source || {};
  const head = band("CBAM 인증서 가격", "EU 집행위원회가 게시한 CBAM 인증서 가격과 추세입니다.", groupTabs("price"), "hb-price");
  if (!rows.length) {
    fill(main, head, empty("가격표를 불러오지 못했습니다. 원문에서 확인해 주세요."), safeLink(source.url, "가격 원문 보기"));
    return;
  }
  const unit = book.unit || "유로";
  const state = { range: "all" };
  const chartHolder = h("div", {});
  const buttons = RANGES.map(([key, label]) => h("button", { type: "button", text: label, "aria-pressed": String(key === state.range), onclick: () => { state.range = key; draw(); } }));
  function draw() {
    const days = RANGES.find(([key]) => key === state.range)[2];
    buttons.forEach((button, index) => button.setAttribute("aria-pressed", String(RANGES[index][0] === state.range)));
    chartHolder.replaceChildren(priceChart(within(rows, days), unit));
  }
  const upcoming = (book.upcoming || []).filter((row) => row.published);
  fill(main,
    head,
    stats(book),
    rows.length >= RANGE_FROM ? h("div", { class: "filters" }, h("div", { class: "seg", role: "group", "aria-label": "기간" }, buttons)) : null,
    h("section", { class: "chart-card", "aria-labelledby": "h-chart" }, [
      h("h2", { id: "h-chart", text: "가격 추세" }),
      h("p", { class: "sub", text: `단위는 ${unit}이며, 적용 기간 동안 같은 가격이 유지되므로 계단형으로 표시합니다.` }),
      chartHolder,
    ]),
    h("section", { class: "stack", "aria-labelledby": "h-table" }, [
      h("h2", { id: "h-table", text: "가격표" }),
      priceTable(rows, unit),
      upcoming.length ? h("p", { class: "count", text: `게시 예정: ${upcoming.map((row) => `${row.label} 가격 ${koreanDate(row.published)}`).join(", ")}` }) : null,
    ]),
    meansSection(book, unit),
    h("section", { class: "stack", "aria-labelledby": "h-method" }, [
      h("h2", { id: "h-method", text: "가격 산정 방법" }),
      bookFigure("price.method", { wide: true }),
      h("ul", { class: "note-list" }, [
        h("li", { text: "가격은 경매에 나온 EU 배출권의 경매 낙찰가격을 가중평균한 값입니다." }),
        h("li", { text: "2026년에는 분기 가격을 네 번 계산해 게시하고, 2027년부터는 주간 가격을 계산해 게시합니다." }),
        h("li", { text: "2026년의 분기 가격은 그 분기가 끝난 다음 첫 주에 계산하며, 그 분기에 EU로 수입된 CBAM 대상 품목의 배출량에 해당하는 CBAM 인증서 판매에 적용됩니다." }),
        h("li", { text: "2027년부터의 주간 가격은 경매가 있었던 주의 다음 주 첫 근무일에 게시되고, 게시된 다음 근무일부터 그다음 주의 첫 근무일까지 적용됩니다. 그 기간에 판매되는 CBAM 인증서의 가격입니다." }),
        h("li", { text: "2027년 2월부터 모든 CBAM 인증서는 공통 중앙 플랫폼에서 구매합니다." }),
      ]),
      h("p", { class: "count" }, [h("span", { text: `${site.priceChecked ? `원문을 마지막으로 확인한 날은 ${koreanDate(site.priceChecked.slice(0, 10))}입니다. ` : ""}정확한 내용은 원문에서 확인해 주세요. ` }), safeLink(source.url, source.name || "가격 원문")]),
      lawRefs(METHOD_REFS, "근거 조문"),
      h("p", { class: "count", text: METHOD_NOTE }),
    ]),
    figureSection("h-purchase", "인증서 구매 절차", "price.purchase", { lead: "2027년 2월 1일부터 승인된 CBAM 신고인이 공통 중앙 플랫폼에서 인증서를 사는 과정입니다." }),
  );
  draw();
}
