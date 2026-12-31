// 같은 품목을 EU로 수출할 때와의 비교. 두 제도 모두 기본값으로 신고한다고 보고 제품 1톤당 금액을 나란히 적는다.
// EU 쪽은 인증서 비용 추정과 같은 셈(calc/compute.js)을 쓴다: 대한민국 기본값에 마크업을 더하고, 무상할당 조정을 뺀 뒤 인증서 가격을 곱한다.
import { estimate as euEstimate } from "../../calc/compute.js";
import { euros, fixed, percent, pounds, tonnes, won } from "../../calc/numbers.js";
import { suggest } from "../../calc/prices.js";
import { CUSTOM, estimate, exchangeOf } from "../../ukcalc/compute.js";
import { h, table } from "../../ui/dom.js";
import { inWon, quarterName } from "./result.js";

// eu: { book(편 자료), path(CBAM 계수의 경로), prices }. EU의 자료가 없거나 그 품목이 EU의 표에 없으면 null
export function europe(book, state, eu) {
  const good = eu && eu.book.goods.find((one) => one.code === state.good.code);
  if (!good) return null;
  const more = h("a", { href: `#calc-${good.code}`, text: "EU 비용 추정에서 이 품목 보기" });
  const title = h("div", { class: "sec-head" }, [h("h2", { id: "h-ukcalc-eu", text: "EU CBAM과 비교(제품 1톤당)" }), more]);
  const wrap = (children) => h("section", { class: "panel ukcalc-eu", "aria-labelledby": "h-ukcalc-eu" }, [title, ...children]);
  if (good.defaults.length > 1) {
    return wrap([h("p", { class: "count", text: "EU의 표는 이 품목을 세부 품목으로 나누어 기본값을 정하고 있어 한 값으로 비교하지 않았습니다. EU 비용 추정에서 세부 품목별로 확인할 수 있습니다." })]);
  }
  const year = state.quarter === CUSTOM ? 2027 : Math.max(2026, Number(state.quarter.slice(0, 4)));
  const price = suggest(eu.prices, year);
  const there = euEstimate(eu.book, eu.path, { good, choice: 0, mode: "default", year, tonnes: 1, price: price.value, prices: eu.prices, carbon: { how: "none" } });
  const here = estimate(book, { ...state, mode: "default", tonnes: 1, relief: { how: "none" } });
  if (!there || !here) return null;
  const row = good.defaults[0].row;
  const origin = row.origin === "kr" ? "대한민국 기본값" : "'그 밖의 나라와 영역' 기본값";
  const money = exchangeOf(book, state.quarter);
  const euWon = money && money.euro ? won((there.costPerTonne / money.euro) * money.won) : "";
  const lines = [
    ["적용하는 기본값", `${origin} ${tonnes(row.total)}에 ${year}년 마크업 ${percent(there.markup)}를 더한 ${tonnes(there.embedded)} tCO2e`, `원산지와 관계없이 같은 값 ${tonnes(here.intensity)} tCO2e`],
    ["무상할당의 반영", `무상할당 조정 ${tonnes(there.covered)} tCO2e를 차감`, "공표 요율에 이미 반영"],
    ["톤당 가격(tCO2e)", `${fixed(price.value, 2)}유로(${price.label} 가격)`, `${fixed(here.rate, 2)}파운드(${quarterName(book, state)})`],
    ["제품 1톤당 추정 금액", `${euros(there.costPerTonne)}유로`, `${pounds(here.due)}파운드`],
    euWon ? ["원화 환산", euWon, inWon(book, here.due, state.quarter)] : null,
  ].filter(Boolean);
  return wrap([
    table(["항목", "EU CBAM", "영국 CBAM"], lines.map(([name, a, b]) => h("tr", {}, [h("th", { scope: "row", text: name }), h("td", { text: a }), h("td", { text: b })])), "EU CBAM과 영국 CBAM 비교"),
    h("p", { class: "count", text: "두 제도 모두 기본값으로 신고하고 탄소가격 차감·경감은 적용하지 않은 경우입니다. EU는 대한민국에서 생산한 제품을 기준으로 계산했습니다." }),
  ]);
}
