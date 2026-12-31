// 그해의 값 가운데 법령으로 정해지지 않아 가정한 것이 있으면 알리는 줄. 추정 결과와 예시 품목의 표가 함께 쓴다.
import { h } from "../../ui/dom.js";

const LATER = "2031년 이후의 CBAM 벤치마크와 부문 간 보정계수는 아직 정해지지 않아 2028~2030년 벤치마크와 보정계수 100%를 적용했습니다.";

// assumed: 셈(calc/compute.js의 estimate)이 돌려준 가정. updating: 고친 벤치마크가 아직 나오지 않았다는 알림(자료의 updating). 적을 것이 없으면 ""
export function flagText(assumed, updating = "") {
  if (assumed.benchmark || assumed.cscf) return LATER;
  return assumed.updated ? updating : "";
}

export function flags(now, book) {
  const text = flagText(now.assumed, book.updating);
  return text ? [h("p", { class: "calc-flag", text })] : [];
}
