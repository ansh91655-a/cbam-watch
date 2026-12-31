// 영국 CBAM 비용 추정을 내려받는 표의 줄들(CSV로 적기 전의 꼴). 수는 자릿수만 줄여 적는다(소수점은 마침표).
// 화면 요소를 다루지 않는다(tests/test_ukcalc.py가 node로 돌린다).
import { CUSTOM, estimate } from "./compute.js";

const round = (value, digits = 5) => Number(Number(value || 0).toFixed(digits));
const METHOD = { default: "default value", actual: "actual emissions" };
const HEAD = ["commodity_code", "goods", "sector", "method", "import_quarter", "tonnes", "cbam_rate_gbp_per_tco2e", "embodied_tco2e_per_t", "embodied_tco2e", "cbam_charge_gbp",
  "carbon_price_relief_gbp", "payable_gbp", "payable_per_t_gbp"];

// 담아 둔 추정들: 추정마다 한 줄과 합계. inputs: estimate가 받는 조건들
// 돌려주는 것: { rows(머리 줄을 넣은 줄들), lines([{ input, now(추정 결과, 추정할 수 없으면 null) }]), charge, relieved, due, emissions }
export function basketRows(book, inputs) {
  const lines = inputs.map((input) => ({ input, now: estimate(book, input) }));
  const done = lines.filter((line) => line.now);
  const total = (key) => done.reduce((sum, line) => sum + line.now[key], 0);
  const sums = { charge: total("charge"), relieved: total("relieved"), due: total("due"), emissions: total("emissions") };
  const rows = [HEAD, ...done.map(({ input, now }) => [input.good.code, input.good.text, input.good.sector, METHOD[now.mode], input.quarter === CUSTOM ? "" : input.quarter, now.tonnes, round(now.rate, 4),
    round(now.intensity), round(now.emissions, 3), round(now.charge, 2), round(now.relieved, 2), round(now.due, 2), round(now.duePerTonne, 4)]),
    ["total", "", "", "", "", "", "", "", round(sums.emissions, 3), round(sums.charge, 2), round(sums.relieved, 2), round(sums.due, 2), ""]];
  return { rows, lines, ...sums };
}
