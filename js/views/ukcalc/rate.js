// 수입 시기와 요율을 정하는 칸. 요율은 영국 재무부가 부문과 분기마다 공표하므로, 공표된 분기를 고르면 그 부문의 요율이 정해진다.
// 아직 공표되지 않은 분기는 '요율 직접 입력'으로 가정해 볼 수 있다.
import { fixed } from "../../calc/numbers.js";
import { CUSTOM, exchangeOf, quarters, rateOf } from "../../ukcalc/compute.js";
import { koreanDate } from "../../ui/format.js";
import { field, numberInput, selectInput } from "../calc/fields.js";

// ctx: { book, state, sector(부문의 이름), show(결과만 다시 그린다), draw(칸들을 다시 그린다) }
export function rateFields(ctx) {
  const { book, state, sector, show, draw } = ctx;
  const rows = quarters(book);
  const options = [...rows.map((row) => [row.period, row.label]), [CUSTOM, "요율 직접 입력"]];
  const picked = rows.find((row) => row.period === state.quarter);
  const quarter = field("ukcalc-quarter", "수입 시기", selectInput("ukcalc-quarter", options, state.quarter, (value) => {
    // 손으로 넣는 쪽으로 바꾸면 보고 있던 요율에서 시작한다
    if (value === CUSTOM && state.rate === "") state.rate = rateOf(book, state) ?? "";
    // 환율을 고시한 값 그대로 두었으면 새로 고른 분기의 고시 환율로 바꾼다. 손으로 고친 환율은 그대로 둔다
    const before = exchangeOf(book, state.quarter), after = exchangeOf(book, value);
    if (before && after && state.relief.rate === before.won) state.relief.rate = after.won;
    state.quarter = value;
    draw("#ukcalc-quarter");
  }), picked ? `${koreanDate(picked.from)}부터 ${koreanDate(picked.to, false)}까지 수입한 물량에 적용됩니다.` : "공표된 요율이 없는 시기를 가정할 때 사용합니다.");
  const rate = state.quarter === CUSTOM
    ? field("ukcalc-rate", "요율(파운드, tCO2e당)", numberInput("ukcalc-rate", state.rate, (value) => { state.rate = value; show(); }), "직접 입력한 값으로 계산합니다.")
    : field("ukcalc-rate", "요율(파운드, tCO2e당)", numberInput("ukcalc-rate", rateOf(book, state), () => {}, { readonly: true }), `${picked.label} ${sector} 부문의 공표 요율 ${fixed(rateOf(book, state) || 0, 2)}파운드입니다.`);
  return [quarter, rate];
}
