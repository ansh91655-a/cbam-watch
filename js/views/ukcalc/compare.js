// 영국 CBAM에서 실제배출량(검증된 배출집약도)으로 신고할 때와 기본값으로 신고할 때를 나란히 비교한다. 같은 품목, 물량, 요율이다.
import { fixed, pounds } from "../../calc/numbers.js";
import { estimate } from "../../ukcalc/compute.js";
import { h, table } from "../../ui/dom.js";

function verdict(gap) {
  if (Math.abs(gap) < 0.005) return "두 신고 방법의 추정 세액이 같습니다.";
  return gap > 0 ? `실제배출량으로 신고하면 기본값으로 신고할 때보다 ${pounds(gap)}파운드 적은 것으로 추정됩니다.` : `실제배출량으로 신고하면 기본값으로 신고할 때보다 ${pounds(-gap)}파운드 많은 것으로 추정됩니다.`;
}

export function compare(book, state, now) {
  if (state.mode !== "actual") return null;
  const other = estimate(book, { ...state, mode: "default" });
  if (!other) return null;
  const lines = [
    ["배출집약도(제품 1톤당 tCO2e)", fixed(other.intensity, 3), fixed(now.intensity, 3)],
    ["CBAM 세액(파운드)", pounds(other.charge), pounds(now.charge)],
    now.relief ? ["탄소가격 경감(파운드)", pounds(other.relieved), pounds(now.relieved)] : null,
    ["납부할 세액(파운드)", pounds(other.due), pounds(now.due)],
  ].filter(Boolean);
  return h("section", { class: "calc-compare", "aria-labelledby": "h-ukcalc-compare" }, [
    h("h3", { id: "h-ukcalc-compare", text: "기본값 신고와 비교" }),
    h("p", { text: verdict(other.due - now.due) }),
    h("p", { class: "calc-even", text: `배출집약도가 제품 1톤당 ${fixed(other.intensity, 3)} tCO2e보다 낮으면 실제배출량으로 신고하는 쪽의 세액이 더 적습니다. 실제배출량은 검증기관의 검증을 받아야 사용할 수 있습니다.` }),
    table(["항목", { text: "기본값으로 신고", num: true }, { text: "실제배출량으로 신고", num: true }],
      lines.map(([name, base, actual]) => h("tr", {}, [h("th", { scope: "row", text: name }), h("td", { class: "num", text: base }), h("td", { class: "num", text: actual })])), "기본값 신고와 실제배출량 신고 비교"),
  ]);
}
