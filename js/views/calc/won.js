// 원화로 함께 보기 위한 환율 칸. 넣지 않으면 유로만 적는다. 참고 환율을 누르면 칸에 넣어 준다.
import { crossRate } from "../../calc/money.js";
import { fixed } from "../../calc/numbers.js";
import { h } from "../../ui/dom.js";
import { field, numberInput } from "./fields.js";

// ctx: { state, exchange(영국 정부의 고시 환율. data/calc.json의 exchange), show(결과만 다시 그린다) }
export function wonField({ state, exchange, show }) {
  const input = numberInput("calc-won", state.won, (value) => { state.won = value; show(); }, { placeholder: "예: 1500" });
  const near = crossRate(exchange);
  const hint = near ? [
    h("span", { text: `영국 국세청이 고시한 ${near.average} 평균 환율(1파운드당 ${fixed(near.won, 2)}원, ${fixed(near.euro, 4)}유로)로 계산하면 1유로당 ${fixed(near.value, 2)}원입니다. ` }),
    h("button", { type: "button", class: "linklike", text: "이 환율 입력", onclick: () => { state.won = near.value; input.value = near.value; show(); } }),
  ] : "입력하면 비용을 원화로도 표시합니다.";
  return field("calc-won", "원화 환율(1유로당 원, 선택)", input, hint);
}
