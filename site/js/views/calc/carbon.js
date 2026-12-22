// 탄소가격 차감을 넣는 칸. 제품을 만든 나라에서 낸 탄소가격만큼 제출할 인증서 수를 줄인다(셈은 calc/carbon.js).
// 실제 배출량으로 신고하면 실질적으로 지불된 탄소가격(인증보고서의 값이나 넣은 값으로 계산한 값)이나 기본 탄소가격으로,
// 기본값으로 신고하면 기본 탄소가격으로만 청구할 수 있다.
import { referencePrice } from "../../calc/carbon.js";
import { fixed } from "../../calc/numbers.js";
import { h } from "../../ui/dom.js";
import { field, group, numberInput, row, seg } from "./fields.js";

const ENTRY = [["report", "인증보고서 값 입력"], ["build", "항목별 계산"]];

// 기준가격 칸의 도움말: 비워 두면 어떤 값을 쓰는지
function referenceHint(state) {
  const known = referencePrice(state.prices, state.year);
  if (!known) return `${state.year}년 인증서 가격이 아직 공개되지 않아, 입력하지 않으면 위의 인증서 가격을 적용합니다.`;
  const mean = `${fixed(known.value, 2)}유로`;
  return known.partial
    ? `입력하지 않으면 ${state.year}년 인증서 가격 중 현재까지 공개된 ${known.count}개의 평균 ${mean}를 적용합니다.`
    : `입력하지 않으면 공개된 ${state.year}년 인증서 가격의 평균 ${mean}를 적용합니다.`;
}

// ctx: { state, show(결과만 다시 그린다), draw(칸들을 다시 그린다) }
export function carbonFields(ctx) {
  const { state, show, draw } = ctx;
  const carbon = state.carbon;
  const actual = state.mode === "actual";
  const set = (key) => (value) => { carbon[key] = value; show(); };
  const known = referencePrice(state.prices, state.year);
  const options = [["none", "적용 안 함"], actual ? ["paid", "실질적으로 지불된 탄소가격"] : null, ["default", "기본 탄소가격"]].filter(Boolean);
  const paid = carbon.how === "paid" && actual;
  return group("h-calc-carbon", "탄소가격 차감", [
    h("p", { class: "count", text: actual
      ? "제품을 생산한 국가에서 지불한 탄소가격이 있으면 그만큼 제출할 인증서 수가 줄어듭니다."
      : "제품을 생산한 국가에서 지불한 탄소가격이 있으면 그만큼 제출할 인증서 수가 줄어듭니다. 기본값으로 신고할 때는 기본 탄소가격으로만 청구할 수 있습니다." }),
    seg("carbon", "탄소가격 차감", options, carbon.how, (how) => { carbon.how = how; draw(`[data-seg="carbon:${how}"]`); }),
    paid ? row("입력 방법", seg("entry", "실질적으로 지불된 탄소가격 입력 방법", ENTRY, carbon.entry, (entry) => { carbon.entry = entry; draw(`[data-seg="entry:${entry}"]`); })) : null,
    paid && carbon.entry === "report" ? h("div", { class: "calc-grid" }, [
      field("calc-cp-euros", "제품 1톤당 실질 지불 탄소가격(유로)", numberInput("calc-cp-euros", carbon.perTonne, set("perTonne")),
        "독립된 자가 인증한 보고서의 값입니다. 무상으로 받은 배출권이나 환급 등 실제로 지불하지 않은 금액은 제외되어 있어야 합니다."),
    ]) : null,
    paid && carbon.entry === "build" ? h("div", { class: "calc-grid" }, [
      field("calc-cp-price", "탄소가격(원, tCO2e당)", numberInput("calc-cp-price", carbon.price, set("price")),
        "배출권거래제의 경우 보고기간의 배출권 경매 낙찰가격을 가중평균한 값입니다. 다른 통화로 지불했다면 해당 통화로 입력합니다."),
      field("calc-cp-rate", "환율(1유로당 원)", numberInput("calc-cp-rate", carbon.rate, set("rate")),
        "법령은 집행위원회가 공개하는 연평균 환율을 적용하도록 정하고 있습니다."),
      field("calc-cp-covered", "탄소가격이 부과된 직접배출량(tCO2e/t)", numberInput("calc-cp-covered", carbon.covered, set("covered"), { placeholder: "위의 직접배출량" }),
        "사업장 배출량 중 제품 1톤에 해당하는 양입니다. 입력하지 않으면 위의 직접배출량을 적용합니다."),
      field("calc-cp-free", "탄소가격 미지불 비율(%)", numberInput("calc-cp-free", carbon.free, set("free"), { max: "100", placeholder: "예: 90" }),
        "무상으로 받은 배출권 등 탄소가격을 지불하지 않은 배출량의 비율입니다."),
      field("calc-cp-other", "추가 지불액(유로, 제품 1톤당)", numberInput("calc-cp-other", carbon.other, set("other")),
        "간접배출량이나 전구물질에 지불된 탄소가격이 있으면 입력합니다."),
    ]) : null,
    carbon.how === "default" ? h("div", { class: "calc-grid" }, [
      field("calc-cp-dcp", "기본 탄소가격(유로, tCO2e당)", numberInput("calc-cp-dcp", carbon.dcp, set("dcp")),
        "EU 집행위원회가 국가별로 정해 CBAM 등록부에 게시하는 값입니다. 법령에 따르면 2027년부터 게시할 수 있습니다."),
    ]) : null,
    paid || carbon.how === "default" ? h("div", { class: "calc-grid" }, [
      field("calc-cp-ref", "기준가격(유로)", numberInput("calc-cp-ref", carbon.ref, set("ref"), { placeholder: known ? fixed(known.value, 2) : null }), referenceHint(state)),
    ]) : null,
  ]);
}
