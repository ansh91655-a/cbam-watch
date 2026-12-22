// 인증서 비용 추정의 수를 화면에 적는 꼴과, 칸에 넣은 값을 수로 읽는 일. 비용 추정의 결과와 품목 한 장 보기가 함께 쓴다. 화면 요소를 다루지 않는다.
export const fixed = (value, digits) => Number(value).toLocaleString("ko-KR", { minimumFractionDigits: digits, maximumFractionDigits: digits });
export const tonnes = (value) => fixed(value, 3);                                   // 톤당 배출량(tCO2e)
export const pieces = (value) => fixed(value, value >= 100 || value === 0 ? 0 : value >= 10 ? 1 : 2); // 인증서 수
export const euros = (value) => fixed(value, value >= 1000 || value === 0 ? 0 : 2);  // 유로
export const pounds = euros;                                                         // 파운드(유로와 같은 자릿수)
export const pence = (value) => fixed(value, 2);                                     // 파운드를 펜스까지
export const weight = (value) => Number(value).toLocaleString("ko-KR", { maximumFractionDigits: 3 }); // 물량(톤): 넣은 그대로, 소수점 셋째 자리까지
export const percent = (value) => `${fixed(value, Number.isInteger(value) ? 0 : 1)}%`;

// 원화로 바꾼 참고 금액: "약 23,460원", "약 1,980만 원", "약 3억 2,400만 원". 백만 원 아래는 십 원까지, 그 위는 만 원까지 적는다.
export function won(value) {
  const whole = Math.round((Number(value) || 0) / 10) * 10;
  if (whole < 1000000) return `약 ${fixed(whole, 0)}원`;
  const man = Math.round(whole / 10000);
  const eok = Math.floor(man / 10000);
  const rest = man % 10000;
  if (!eok) return `약 ${fixed(man, 0)}만 원`;
  return rest ? `약 ${fixed(eok, 0)}억 ${fixed(rest, 0)}만 원` : `약 ${fixed(eok, 0)}억 원`;
}

// 칸에 넣은 값: 0 이상의 수이면 그 수, 비었거나 수가 아니면 null
export function amount(value) {
  if (value === "" || value === null || value === undefined) return null;
  const number = Number(value);
  return Number.isFinite(number) && number >= 0 ? number : null;
}
