// 영국 CBAM 비용 추정의 셈. 화면과 떨어져 있어 시험할 수 있다(tests/test_ukcalc.py가 node로 돌린다).
// 자료(data/ukcalc.json)는 영국 정부가 공표한 분기별 요율과 기본값 표에서 만든 것이고, 여기에서는 영국 법령의 식을 그대로 따른다.
//   내재배출량(tCO2e) = 무게(톤) × 기본값                    기본값으로 신고할 때
//                     = 무게(톤) × 배출집약도                실제배출량으로 신고할 때(배출집약도는 소수점 다섯째 자리까지 반올림)
//   세액(파운드)      = 내재배출량 × 그 부문과 수입한 분기의 요율
//   낼 금액           = 세액 − 탄소가격 경감(세액을 넘지 못한다)
// 탄소가격 경감의 셈은 relief.js가 한다. 물량과 배출량은 톤 단위로 반올림하지 않는다(화면의 '계산 근거와 가정'에 적었다).
import { amount } from "../calc/numbers.js";
import { headWords } from "../calc/tables.js";
import { relief } from "./relief.js";

export const CUSTOM = "custom";          // 요율을 손으로 넣은 것
const INTENSITY_DIGITS = 5;              // 배출집약도를 반올림하는 자리(SI 2026/995 제5조)

// 사이트에 실린 짧은 꼴(자리로 읽는 배열)을 이름이 붙은 꼴로 편다.
export function unpack(book) {
  const heads = headWords(book.heads);
  return { ...book, goods: (book.goods || []).map(([code, text, sector, value, note, ko]) => ({ code, text, ko: ko || "", also: heads[code.slice(0, 4)] || [], sector, value, note: note || "" })) };
}

export const roundIntensity = (value) => Number(Number(value).toFixed(INTENSITY_DIGITS));

// 요율이 공표된 분기들(이른 것부터)
export const quarters = (book) => [...(book.quarters || [])].sort((a, b) => a.from.localeCompare(b.from));

// 처음에 골라 둘 분기: 오늘이 든 분기의 요율이 있으면 그 분기, 없으면 오늘 뒤에 시작하는 가장 이른 분기, 그것도 없으면 가장 최근 분기
export function startQuarter(book, today) {
  const rows = quarters(book);
  const now = rows.find((row) => row.from <= today && today <= row.to) || rows.find((row) => row.from > today) || rows[rows.length - 1];
  return now ? now.period : CUSTOM;
}

// 그 분기의 수입분에 쓰는 고시 환율(1파운드당 원과 유로). 그 분기의 것이 없으면 가장 최근의 것, 하나도 없으면 null
export function exchangeOf(book, period) {
  const rows = book.exchange || [];
  return rows.find((row) => row.period === period) || rows[rows.length - 1] || null;
}

// 요율(파운드/tCO2e). 손으로 넣은 것이면 그 값, 분기를 골랐으면 그 분기와 부문의 값. 없으면 null
export function rateOf(book, input) {
  if (input.quarter === CUSTOM) return amount(input.rate);
  const row = quarters(book).find((one) => one.period === input.quarter);
  const value = row && input.good ? row.rates[input.good.sector] : null;
  return typeof value === "number" ? value : null;
}

// 제품 1톤당 내재배출량. 아직 정할 수 없으면 null
export function intensityOf(input) {
  if (input.mode !== "actual") return input.good.value;
  const given = amount(input.intensity);
  return given === null ? null : roundIntensity(given);
}

// 추정 하나.
// input: { good, mode("default" | "actual"), intensity(제품 1톤당 tCO2e), tonnes(무게), quarter, rate(손으로 넣은 요율), relief(relief.js가 읽는 조건) }
// 돌려주는 값의 단위: 톤당 배출량은 tCO2e/t, 금액은 파운드
export function estimate(book, input) {
  if (!input.good) return null;
  const rate = rateOf(book, input);
  const intensity = intensityOf(input);
  if (rate === null || intensity === null) return null;
  const tonnes = amount(input.tonnes) || 0;
  const emissions = tonnes * intensity;
  const charge = emissions * rate;
  const chargePerTonne = intensity * rate;
  const cut = relief(input.relief, intensity, tonnes);
  const relieved = cut ? Math.min(cut.total, charge) : 0;                                     // 경감은 세액까지만 받을 수 있다
  const relievedPerTonne = !cut ? 0 : tonnes ? relieved / tonnes : Math.min(cut.perTonne, chargePerTonne);
  return {
    mode: input.mode, rate, intensity, tonnes, emissions, charge, chargePerTonne,
    relief: cut, relieved, relievedPerTonne, capped: Boolean(cut) && cut.perTonne > chargePerTonne + 1e-9,
    due: charge - relieved, duePerTonne: chargePerTonne - relievedPerTonne,
  };
}

// 여러 분기의 추정(다른 조건은 그대로 두고 분기만 바꾼다)
export function byQuarter(book, input) {
  return quarters(book).map((row) => ({ quarter: row, now: estimate(book, { ...input, quarter: row.period }) })).filter((row) => row.now);
}
