// 영국 비용 추정의 결과: 납부할 세액, 제품 1톤당 금액, 내재배출량과 그 계산 내역.
// 기본값 신고와의 비교는 compare.js, 여러 품목 합산은 basket.js, EU CBAM과의 비교는 europe.js가 짓는다.
import { fixed, pence, pounds, tonnes, weight, won } from "../../calc/numbers.js";
import { CUSTOM, estimate, exchangeOf, quarters } from "../../ukcalc/compute.js";
import { h } from "../../ui/dom.js";
import { splitBar } from "../../ui/splitbar.js";
import { SECTOR } from "../calc/picker.js";
import { compare } from "./compare.js";

const intensity = (value) => fixed(value, 5).replace(/0{1,2}$/, "");   // 배출집약도: 소수점 셋째 자리까지는 늘 적고, 다섯째 자리까지 있으면 다 적는다
export const quarterName = (book, state) => (state.quarter === CUSTOM ? "직접 입력한 요율" : (quarters(book).find((row) => row.period === state.quarter) || {}).label || "");

// 영국 국세청의 고시 환율로 바꾼 원화 참고 금액. 환율 자료가 없으면 빈 글. period: 수입 분기(그 분기에 쓰는 환율로 바꾼다)
export function inWon(book, value, period) {
  const money = exchangeOf(book, period);
  return money && value > 0 ? won(value * money.won) : "";
}

function stat(label, value, unit, notes, hero) {
  return h("div", { class: hero ? "stat stat-hero" : "stat" }, [
    h("span", { class: "stat-label", text: label }),
    h("span", { class: "stat-value" }, [h("span", { text: value }), h("small", { text: unit })]),
    ...notes.filter(Boolean).map((text) => h("span", { class: "stat-note", text })),
  ]);
}

function stats(book, now, state) {
  const when = state.quarter === CUSTOM ? "" : `${quarterName(book, state)} `;
  return h("div", { class: "stats calc-stats" }, [
    stat("납부할 세액(추정)", pounds(now.due), "파운드", [`${when}수입분 ${weight(now.tonnes)}톤`, inWon(book, now.due, state.quarter)], true),
    stat("제품 1톤당", pounds(now.duePerTonne), "파운드", [`요율 ${fixed(now.rate, 2)}파운드/tCO2e 기준`, inWon(book, now.duePerTonne, state.quarter)]),
    stat("내재배출량", fixed(now.emissions, now.emissions >= 100 ? 0 : 1), "tCO2e", [`제품 1톤당 ${intensity(now.intensity)} tCO2e`]),
  ]);
}

function reliefText(now) {
  const cut = now.relief;
  const covered = cut.whole ? `내재배출량 전체 ${intensity(cut.covered)}` : `제도가 적용된 내재배출량 ${tonnes(cut.covered)}`;
  const how = `실효 탄소가격 ${fixed(cut.price, 0)}원 × ${covered} tCO2e/t × 물량 ${weight(now.tonnes)}톤 = ${fixed(cut.foreign, 0)}원. 환율 ${fixed(cut.rate, 4)}로 나누어 소수점 둘째 자리까지 버림한 금액은 ${pence(cut.total)}파운드입니다.`;
  return now.capped ? `${how} 경감액은 세액을 넘을 수 없어 세액까지만 적용했습니다.` : how;
}

function steps(book, now, state) {
  const source = now.mode === "actual" ? "입력한 배출집약도" : "영국 정부가 공표한 기본값";
  const rate = state.quarter === CUSTOM ? "직접 입력한 요율" : `${quarterName(book, state)} ${SECTOR[state.good.sector]} 부문의 공표 요율`;
  const rows = [
    ["내재배출량", `${fixed(now.emissions, 3)} tCO2e`, `${source} ${intensity(now.intensity)} tCO2e/t × 물량 ${weight(now.tonnes)}톤.`],
    ["CBAM 세액", `${pence(now.charge)}파운드`, `내재배출량 × 요율 ${fixed(now.rate, 2)}파운드. ${rate}입니다.`],
    now.relief ? ["탄소가격 경감", `${pence(now.relieved)}파운드`, reliefText(now)] : null,
    ["납부할 세액", `${pence(now.due)}파운드`, now.relief ? "CBAM 세액에서 탄소가격 경감액을 뺀 값입니다." : "적용할 탄소가격 경감이 없어 CBAM 세액과 같습니다."],
  ].filter(Boolean);
  return h("dl", { class: "calc-steps" }, rows.flatMap(([name, value, how]) => [h("dt", { text: name }), h("dd", {}, [h("b", { text: value }), h("span", { text: how })])]));
}

// 세액이 경감액과 납부할 세액으로 어떻게 나뉘는지(경감을 적용했을 때만)
function split(now) {
  if (!now.relief || !now.chargePerTonne) return null;
  const share = (value) => (value / now.chargePerTonne) * 100;
  return splitBar({
    label: `제품 1톤당 CBAM 세액 ${pounds(now.chargePerTonne)}파운드 중 탄소가격 경감 ${pounds(now.relievedPerTonne)}파운드, 납부할 세액 ${pounds(now.duePerTonne)}파운드`,
    parts: [
      { name: "탄소가격 경감", share: share(now.relievedPerTonne), note: `${pounds(now.relievedPerTonne)}파운드`, tone: "cut" },
      { name: "납부할 세액", share: share(now.duePerTonne), note: `${pounds(now.duePerTonne)}파운드`, tone: "pay" },
    ],
  });
}

// 아직 추정할 수 없을 때의 안내
function waiting(state) {
  if (state.mode === "actual" && state.intensity === "") return "배출집약도를 입력하면 추정 결과가 표시됩니다.";
  return "요율을 입력하면 추정 결과가 표시됩니다.";
}

// 돌려주는 것: { nodes(화면에 놓을 것들), ready(추정이 나왔는지), bar(화면 아래에 붙는 결과 줄의 값), said(화면 낭독기에 알릴 한 줄) }
export function result(book, state) {
  const now = estimate(book, state);
  if (!now) return { nodes: [h("p", { class: "empty", text: waiting(state) })], ready: false, bar: null, said: waiting(state) };
  const nodes = [
    stats(book, now, state),
    h("section", { class: "panel calc-detail", "aria-labelledby": "h-ukcalc-steps" }, [
      h("h2", { id: "h-ukcalc-steps", text: "계산 내역" }),
      split(now),
      steps(book, now, state),
      compare(book, state, now),
    ]),
  ];
  const money = inWon(book, now.due, state.quarter);
  const bar = [["납부할 세액(추정)", `${pounds(now.due)}파운드`], ["제품 1톤당", `${pounds(now.duePerTonne)}파운드`], money ? ["원화", money] : null].filter(Boolean);
  return { nodes, ready: true, bar, said: `납부할 세액은 ${pounds(now.due)}파운드, 제품 1톤당 ${pounds(now.duePerTonne)}파운드로 추정됩니다.` };
}
