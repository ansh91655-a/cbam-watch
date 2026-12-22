// 영국 CBAM의 생산 기반 탄소가격 경감. 화면과 떨어져 있어 시험할 수 있다(tests/test_ukcalc.py가 node로 돌린다).
//   경감액       = 실효 탄소가격(A) × 적격 탄소가격제도가 적용된 내재배출량(B)        SI 2026/809 제13조(1)
//   실효 탄소가격 = 탄소가격이 적용된 배출량의 가격 합계 ÷ 관련 배출량 전체 − 배출량 1톤당 받은 금전 지원   제12조(1)
// 외화로 셈한 금액은 영국 국세청이 고시한 환율로 파운드로 바꾸고, 바꾼 금액은 소수점 둘째 자리까지 버린다(제14조, 국세청 고시).
import { amount } from "../calc/numbers.js";

// 소수점 둘째 자리까지 버린다. 1e-6은 10.10이 10.09가 되는 셈 오차를 막는다
export const floorPence = (value) => Math.floor(value * 100 + 1e-6) / 100;

// 실효 탄소가격(외화, tCO2e당). 넣지 않았으면 null
//   entry "effective": 검증 양식으로 구한 실효 탄소가격을 그대로 넣음
//   entry "build":     명목 탄소가격, 무상으로 받은 배출권의 비율(%), 배출량 1톤당 지원금으로 셈함
export function effectivePrice(input) {
  if (input.entry !== "build") return amount(input.effective);
  const headline = amount(input.headline);
  if (headline === null) return null;
  const free = Math.min(amount(input.free) || 0, 100);
  return Math.max(0, headline * (1 - free / 100) - (amount(input.support) || 0));
}

// input: { how("none" | "production"), entry, effective, headline, free, support, covered(제품 1톤당 제도가 적용된 배출량. 비우면 내재배출량 전체), rate(1파운드당 외화) }
// intensity: 제품 1톤당 내재배출량, tonnes: 물량
// 돌려주는 것: { total(물량 전체의 경감액, 파운드), perTonne(제품 1톤당, 버리기 전), price(실효 탄소가격, 외화), covered, whole, rate, foreign(물량 전체의 외화 금액) } 또는 null
export function relief(input, intensity, tonnes) {
  if (!input || input.how !== "production") return null;
  const price = effectivePrice(input);
  const rate = amount(input.rate);
  if (price === null || !rate) return null;
  const given = amount(input.covered);
  const covered = given === null ? intensity : Math.min(given, intensity);   // 제도가 적용된 양은 내재배출량을 넘을 수 없다
  const perTonne = (price * covered) / rate;
  return { total: floorPence(perTonne * tonnes), perTonne, foreign: price * covered * tonnes, price, covered, whole: given === null, rate };
}
