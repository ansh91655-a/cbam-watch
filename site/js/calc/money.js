// 유로로 셈한 금액을 원화로 바꾸는 일. 환율은 넣은 값만 쓴다. 참고할 환율은 영국 정부가 분기마다 고시하는 환율(파운드당 원과 유로)에서 어림한다.
// 화면 요소를 다루지 않는다(tests/test_calc_paper.py가 node로 돌린다).
import { amount, fixed, won } from "./numbers.js";

// 넣은 환율로 바꾼 참고 금액("약 1,980만 원"). 환율을 넣지 않았거나 금액이 0이면 빈 글
export function inWon(euros, rate) {
  const one = amount(rate);
  return one && euros > 0 ? won(euros * one) : "";
}

// 고시 환율의 가장 최근 줄에서 어림한 1유로당 원: { value(소수점 둘째 자리까지), won과 euro(고시된 1파운드당 금액), average("2026년 4분기": 평균을 낸 분기) }. 자료가 없으면 null
export function crossRate(exchange) {
  const row = (exchange || []).filter((one) => one.won > 0 && one.euro > 0).at(-1);
  return row ? { value: Math.round((row.won / row.euro) * 100) / 100, won: row.won, euro: row.euro, average: quarterText(row.average || "") } : null;
}

export const quarterText = (period) => String(period).replace(/^(\d{4})-Q([1-4])$/, "$1년 $2분기");

export const rateText = (rate) => `1유로당 ${fixed(rate, Number.isInteger(rate) ? 0 : 2)}원`;
