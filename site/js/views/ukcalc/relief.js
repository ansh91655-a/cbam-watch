// 탄소가격 경감을 넣는 칸. 제품을 만든 사업장이 적격 탄소가격제도에 참여해 탄소가격을 부담했으면 그만큼 낼 금액이 줄어든다(셈은 ukcalc/relief.js).
import { fixed } from "../../calc/numbers.js";
import { h } from "../../ui/dom.js";
import { exchangeOf } from "../../ukcalc/compute.js";
import { field, group, numberInput, row, seg } from "../calc/fields.js";

const HOW = [["none", "적용 안 함"], ["production", "생산 기반 탄소가격 경감"]];
const ENTRY = [["effective", "실효 탄소가격 입력"], ["build", "항목별 계산"]];

// ctx: { book, state, show, draw }
export function reliefFields(ctx) {
  const { book, state, show, draw } = ctx;
  const relief = state.relief;
  const on = relief.how === "production";
  const set = (key) => (value) => { relief[key] = value; show(); };
  const official = exchangeOf(book, state.quarter);
  const rateHint = official
    ? `영국 국세청이 고시한 ${official.label} 수입분 적용 환율(${official.average} 평균)은 1파운드당 ${fixed(official.won, 4)}원입니다.`
    : "영국 국세청이 분기별로 고시하는 환율을 입력합니다.";
  return group("h-ukcalc-relief", "탄소가격 경감", [
    h("p", { class: "count", text: "생산 사업장이 적격 탄소가격제도에 참여해 부담한 탄소가격이 있으면 영국 수입자가 경감을 신청할 수 있습니다. 검증기관이 작성한 탄소가격 검증 양식이 필요합니다." }),
    seg("uk-relief", "탄소가격 경감", HOW, relief.how, (how) => { relief.how = how; draw(`[data-seg="uk-relief:${how}"]`); }),
    on ? row("입력 방법", seg("uk-entry", "실효 탄소가격 입력 방법", ENTRY, relief.entry, (entry) => { relief.entry = entry; draw(`[data-seg="uk-entry:${entry}"]`); })) : null,
    on ? h("div", { class: "calc-grid" }, [
      relief.entry === "effective" ? field("ukcalc-effective", "실효 탄소가격(원, tCO2e당)", numberInput("ukcalc-effective", relief.effective, set("effective")),
        "탄소가격 검증 양식의 자료로 계산한 값입니다. 무상으로 받은 배출권과 금전 지원을 제외한 금액입니다.") : null,
      relief.entry === "build" ? field("ukcalc-headline", "명목 탄소가격(원, tCO2e당)", numberInput("ukcalc-headline", relief.headline, set("headline")),
        "무상할당 등을 반영하기 전의 가격입니다. 수입한 분기의 직전 분기 가격을 입력하며, 변동 가격이면 그 분기의 평균을 입력합니다.") : null,
      relief.entry === "build" ? field("ukcalc-free", "무상으로 받은 배출권 비율(%)", numberInput("ukcalc-free", relief.free, set("free"), { max: "100", placeholder: "예: 90" }),
        "사업장의 연간 관련 배출량 중 무상 배출권으로 충당한 비율입니다.") : null,
      relief.entry === "build" ? field("ukcalc-support", "금전 지원(원, tCO2e당)", numberInput("ukcalc-support", relief.support, set("support")),
        "배출량과 연계된 환급이나 지원금을 연간 관련 배출량으로 나눈 값입니다. 없으면 비워 둡니다.") : null,
      field("ukcalc-covered", "제도가 적용된 내재배출량(tCO2e/t)", numberInput("ukcalc-covered", relief.covered, set("covered"), { placeholder: "내재배출량 전체" }),
        "제품 1톤당 값입니다. 탄소가격제도가 적용되지 않은 배출량이 있으면 제외한 값을 입력합니다."),
      field("ukcalc-exchange", "환율(1파운드당 원)", numberInput("ukcalc-exchange", relief.rate, set("rate")), rateHint),
    ]) : null,
  ]);
}
