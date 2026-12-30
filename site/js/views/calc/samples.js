// 품목을 고르기 전에 보이는 표: 예시 품목마다 제품 1톤당 추정을 미리 적어 두고, 품목 이름을 누르면 그 품목으로 추정을 시작한다.
// EU와 영국의 비용 추정이 함께 쓴다. 비용의 칸에는 연도별 추정과 같은 작은 막대를 둔다.
import { estimate } from "../../calc/compute.js";
import { examplesIn } from "../../calc/examples.js";
import { euros, fixed, pounds, tonnes } from "../../calc/numbers.js";
import { CUSTOM as TYPED, estimate as ukEstimate, quarters } from "../../ukcalc/compute.js";
import { h, table } from "../../ui/dom.js";
import { flags } from "./flags.js";
import { SECTOR, spaced } from "./picker.js";
import { priceName } from "./price.js";

// rows: [{ good, name, cells(가운데 칸의 글들), cost(수) }], heads: 칸의 이름들, money: 금액을 적는 함수, said: 표 위에 덧붙일 알림
function panel(id, { heads, rows, money, note, said, onPick }) {
  if (!rows.length) return null;
  const top = Math.max(...rows.map((row) => row.cost)) || 1;
  return h("section", { class: "stack calc-samples", "aria-labelledby": id }, [
    h("h2", { id, text: "예시 품목의 제품 1톤당 추정" }),
    h("p", { class: "sub calc-sub", text: `${note} 품목을 선택하면 물량과 신고 방법을 반영한 추정 결과가 표시됩니다.` }),
    ...(said || []),
    table(["품목", "부문", ...heads.map((text) => ({ text, num: true }))], rows.map((row) => h("tr", {}, [
      h("td", { class: "calc-sample" }, [h("button", { type: "button", class: "linklike", onclick: () => onPick(row.good), text: row.name }), h("span", { class: "cn-code", text: spaced(row.good.code) })]),
      h("td", { text: SECTOR[row.good.sector] || row.good.sector }),
      ...row.cells.map((text) => h("td", { class: "num", text })),
      h("td", { class: "num calc-cost" }, [h("span", { class: "calc-mini", "aria-hidden": "true", style: `--share:${(row.cost / top).toFixed(3)}` }), h("b", { text: money(row.cost) })]),
    ])), "예시 품목의 제품 1톤당 추정"),
  ]);
}

// EU: 대한민국 기본값으로 신고할 때. state의 수입 연도와 인증서 가격, 경로를 그대로 쓴다. 가격을 넣지 않았으면 표를 두지 않는다
export function samples(book, path, state, prices, onPick) {
  if (!(Number(state.price) > 0)) return null;
  const rows = examplesIn(book.goods).map(({ good, name }) => {
    const now = estimate(book, path, { ...state, good, choice: 0, mode: "default", tonnes: 1, carbon: null });
    return now && { good, name, now, cells: [tonnes(now.embedded), tonnes(now.allocation), tonnes(now.perTonne)], cost: now.costPerTonne, home: good.defaults[0].row.origin === "kr" };
  }).filter(Boolean);
  const proposed = path.key !== "current" && state.year >= 2028;   // 개정안의 계수를 골라 두었고, 그 계수가 현행과 다른 해
  const others = rows.filter((row) => !row.home).map((row) => row.name);
  const values = others.length ? `대한민국 기본값(${others.join(", ")}은 '그 밖의 나라와 영역'의 기본값)` : "대한민국 기본값";
  return panel("h-calc-samples", { rows, onPick, money: euros, heads: ["내재배출량(tCO2e)", "무상할당 조정(tCO2e)", "인증서(개)", "비용(유로)"],
    said: rows.length ? flags(rows[0].now, book) : [],
    note: `${state.year}년 수입분을 ${values}에 마크업을 더해 신고하고 ${priceName(prices, state)}를 적용한 값입니다.${proposed ? ` CBAM 계수는 '${path.name}' 값을 적용했습니다.` : ""}` });
}

// 영국: 영국 정부의 기본값으로 신고할 때. 지금 고른 분기의 요율이나 직접 입력한 요율을 쓴다
export function ukSamples(book, state, onPick) {
  const rows = examplesIn(book.goods).map(({ good, name }) => {
    const now = ukEstimate(book, { good, mode: "default", tonnes: 1, quarter: state.quarter, rate: state.rate, relief: null });
    return now && { good, name, cells: [tonnes(now.intensity), fixed(now.rate, 2)], cost: now.chargePerTonne };
  }).filter(Boolean);
  const quarter = quarters(book).find((row) => row.period === state.quarter);
  return panel("h-ukcalc-samples", { rows, onPick, money: pounds, heads: ["기본값(tCO2e)", "요율(파운드, tCO2e당)", "세액(파운드)"],
    note: `${quarter ? `${quarter.label} 수입분을 ` : state.quarter === TYPED ? "직접 입력한 요율을 적용하고 " : ""}영국 정부의 기본값으로 신고할 때의 값입니다.` });
}
