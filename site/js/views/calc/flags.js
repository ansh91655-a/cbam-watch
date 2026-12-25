// 그해의 값 가운데 법령으로 정해지지 않아 가정한 것이 있으면 알리는 줄. 추정 결과와 예시 품목의 표가 함께 쓴다.
import { h } from "../../ui/dom.js";

const LATER = "2031년 이후의 CBAM 벤치마크와 부문 간 보정계수는 아직 정해지지 않아 2028~2030년 벤치마크와 보정계수 100%를 적용했습니다.";
const UPDATED = "2027년 수입분부터는 개정된 CBAM 벤치마크가 적용될 예정입니다. 현행 값으로 계산한 참고용 추정입니다.";

// assumed: 셈(calc/compute.js의 estimate)이 돌려준 가정. 적을 것이 없으면 ""
export function flagText(assumed) {
  if (assumed.benchmark || assumed.cscf) return LATER;
  return assumed.updated ? UPDATED : "";
}

export function flags(now) {
  const text = flagText(now.assumed);
  return text ? [h("p", { class: "calc-flag", text })] : [];
}
