// 추정 결과: 인증서 수와 비용, 제품 1톤의 배출량이 어떻게 나뉘는지, 계산 내역, 기본값과의 견줌, 연도별 추정.
// 계산 내역은 steps.js, 견줌은 compare.js, 연도별 표는 yearly.js가 짓는다.
import { estimate } from "../../calc/compute.js";
import { yearlyRows } from "../../calc/export.js";
import { inWon } from "../../calc/money.js";
import { euros, fixed, pieces, tonnes, weight } from "../../calc/numbers.js";
import { csvText } from "../../ui/csv.js";
import { h } from "../../ui/dom.js";
import { icon } from "../../ui/icons.js";
import { saveCsv } from "../../ui/save.js";
import { splitBar } from "../../ui/splitbar.js";
import { compare } from "./compare.js";
import { steps } from "./steps.js";
import { yearly } from "./yearly.js";

// 넣은 환율로 바꾼 원화 참고 금액. 환율을 넣지 않았으면 적지 않는다
const won = (value, state) => (inWon(value, state.won) ? h("span", { class: "stat-note calc-won", text: `원화 ${inWon(value, state.won)}` }) : null);

function stats(now, state) {
  return h("div", { class: "stats calc-stats" }, [
    h("div", { class: "stat stat-hero" }, [
      h("span", { class: "stat-label", text: "제출할 인증서(추정)" }),
      h("span", { class: "stat-value" }, [h("span", { text: pieces(now.certificates) }), h("small", { text: "개" })]),
      h("span", { class: "stat-note", text: `${now.year}년 수입분 ${weight(state.tonnes || 0)}톤` }),
    ]),
    h("div", { class: "stat" }, [
      h("span", { class: "stat-label", text: "인증서 비용(추정)" }),
      h("span", { class: "stat-value" }, [h("span", { text: euros(now.cost) }), h("small", { text: "유로" })]),
      won(now.cost, state),
      h("span", { class: "stat-note", text: `인증서 가격 ${fixed(state.price || 0, 2)}유로 기준` }),
    ]),
    h("div", { class: "stat" }, [
      h("span", { class: "stat-label", text: "제품 1톤당" }),
      h("span", { class: "stat-value" }, [h("span", { text: euros(now.costPerTonne) }), h("small", { text: "유로" })]),
      won(now.costPerTonne, state),
      h("span", { class: "stat-note", text: `인증서 ${tonnes(now.perTonne)}개` }),
    ]),
  ]);
}

// 제품 1톤의 내재배출량을 몫으로 나눈 막대: 무상할당 조정, (있으면) 탄소가격 차감, 인증서 대상.
// 색만으로 가리지 않도록 범례에 이름과 값을 함께 적는다.
function split(now) {
  const whole = now.embedded || 1;
  const share = (value) => (value / whole) * 100;
  const cut = now.deduction ? `, 탄소가격 차감 ${tonnes(now.relieved)}톤` : "";
  return splitBar({
    label: `제품 1톤의 내재배출량 ${tonnes(now.embedded)}톤 중 무상할당 조정 ${tonnes(now.covered)}톤${cut}, 인증서 대상 ${tonnes(now.perTonne)}톤`,
    parts: [
      { name: "무상할당 조정", share: share(now.covered), note: `${tonnes(now.covered)} tCO2e`, tone: "free" },
      now.deduction ? { name: "탄소가격 차감", share: share(now.relieved), note: `${tonnes(now.relieved)} tCO2e`, tone: "cut" } : null,
      { name: "인증서 대상", share: share(now.perTonne), note: `${tonnes(now.perTonne)} tCO2e`, tone: "pay" },
    ].filter(Boolean),
  });
}

// 넣은 물량이 50톤 이하이면 소량 수입자의 면제를 알린다. 면제는 한 품목이 아니라 수입자의 한 해 합계로 가리므로, 면제된다고 단정하지 않는다
const THRESHOLD = 50;   // CBAM 규정 부속서 VII의 단일 중량 임계값(톤). 전력과 수소에는 적용되지 않는다
function small(state) {
  if (state.good.sector === "hydrogen" || !(state.tonnes > 0) || state.tonnes > THRESHOLD) return null;
  return h("p", { class: "calc-flag" }, [
    h("span", { text: `입력한 물량이 ${THRESHOLD}톤 이하입니다. 수입자가 한 해 동안 수입한 대상 품목(전력과 수소 제외)의 순중량 합계도 ${THRESHOLD}톤을 넘지 않으면 CBAM 의무가 면제됩니다. ` }),
    h("a", { href: "#handbook-scope", text: "면제 기준 보기" }),
  ]);
}

// 그해의 값 가운데 법령으로 정해지지 않아 가정한 것이 있으면 알린다.
function flags(now) {
  const found = [];
  if (now.assumed.benchmark || now.assumed.cscf) found.push("2031년 이후의 CBAM 벤치마크와 부문 간 보정계수는 아직 정해지지 않아 2028~2030년 벤치마크와 보정계수 100%를 적용했습니다.");
  else if (now.assumed.updated) found.push("2027년 수입분부터는 개정된 CBAM 벤치마크가 적용될 예정입니다. 현행 값으로 계산한 참고용 추정입니다.");
  return found.map((text) => h("p", { class: "calc-flag", text }));
}

// 아직 추정할 수 없을 때의 안내
function waiting(state) {
  if (state.mode === "actual") return "제품 1톤당 직접배출량을 입력하면 추정 결과가 표시됩니다.";
  return "이 조건으로는 추정할 수 없습니다. 연도와 값을 확인해 주세요.";
}

// state: 넣은 조건(views/calc.js), path: CBAM 계수의 경로.
// print: 인쇄 줄(views/calc/paper.js의 printBar).
// 돌려주는 것: { nodes(화면에 놓을 것들), ready(추정이 나왔는지), said(화면 낭독기에 알릴 한 줄) }
export function result(book, path, state, print) {
  const now = estimate(book, path, state);
  if (!now) return { nodes: [h("p", { class: "empty", text: waiting(state) })], ready: false, said: waiting(state) };
  const row = (state.good.defaults[state.choice] || state.good.defaults[0]).row;
  const nodes = [
    stats(now, state),
    small(state),
    ...flags(now),
    print,
    h("section", { class: "panel calc-detail", "aria-labelledby": "h-calc-split" }, [
      h("h2", { id: "h-calc-split", text: `제품 1톤의 배출량(${now.year}년)` }),
      split(now),
      steps(book, now, state, row),
      h("p", { class: "count", text: "내재배출량, 마크업, CBAM 벤치마크 등 주요 용어의 의미는 아래 '용어 설명'에서 확인할 수 있습니다." }),
      compare(book, path, state, now),
    ]),
    h("section", { class: "stack", "aria-labelledby": "h-calc-years" }, [
      h("div", { class: "sec-head" }, [
        h("h2", { id: "h-calc-years", text: "연도별 추정" }),
        h("button", { type: "button", class: "btn", onclick: () => saveCsv(`cbam-estimate-${state.good.code}.csv`, csvText(yearlyRows(book, path, state))) },
          [icon("download", 15), h("span", { text: "표 내려받기(CSV)" })]),
      ]),
      ...yearly(book, path, state),
    ]),
  ];
  return { nodes: nodes.filter(Boolean), ready: true, said: `제출할 인증서 ${pieces(now.certificates)}개, 인증서 비용 ${euros(now.cost)}유로로 추정됩니다.` };
}
