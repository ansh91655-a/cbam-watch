// 추정 결과를 요약본 한 장으로 인쇄하는 일. 화면에는 제목 칸과 단추만 두고, 누르면 이 한 장만 찍는다(css/calc-paper.css: html[data-paper]).
// 한 장에는 결과, 넣은 조건, 제품 1톤의 계산, 연도별 추정, (담아 둔 것이 있으면) 여러 품목의 합계, 유의 사항과 근거를 싣는다.
import { series } from "../../calc/compute.js";
import { basketRows } from "../../calc/export.js";
import { inWon, rateText } from "../../calc/money.js";
import { amount, euros, fixed, percent, pieces, tonnes, weight } from "../../calc/numbers.js";
import { fill, h, table } from "../../ui/dom.js";
import { koreanDate } from "../../ui/format.js";
import { icon } from "../../ui/icons.js";
import { method } from "./basket.js";
import { spaced } from "./picker.js";
import { steps } from "./steps.js";

const TITLE = "EU CBAM 인증서 비용 추정";
const num = (text) => ({ text, num: true });
const cell = (text) => h("td", { class: "num", text });

function facts(rows) {
  return h("dl", { class: "paper-facts" }, rows.filter(Boolean).map(([name, value]) => h("div", {}, [h("dt", { text: name }), h("dd", {}, value)])));
}

function conditions({ state, now, path, price }) {
  const good = state.good;
  const choice = good.defaults.length > 1 ? (good.defaults[state.choice] || good.defaults[0]).row.text : "";
  return facts([
    ["품목", [h("b", { text: spaced(good.code) }), good.ko ? h("span", { text: ` ${good.ko} ` }) : " ", h("span", { class: "paper-en", lang: "en", text: good.text })]],
    choice ? ["세부 품목", h("span", { lang: "en", text: choice })] : null,
    ["수입 연도와 물량", `${now.year}년, ${weight(state.tonnes || 0)}톤`],
    ["신고 방법", method(state, now)],
    ["인증서 가격", `${fixed(state.price || 0, 2)}유로${price ? `(${price})` : ""}`],
    ["CBAM 계수", `${path.name} ${percent(now.factor)}`],
    amount(state.won) ? ["원화 환산", `${rateText(amount(state.won))}(입력한 환율)`] : null,
  ]);
}

function headline(now, state) {
  const money = (value) => [h("b", { text: `${euros(value)}유로` }), h("span", { text: inWon(value, state.won) })];
  return h("div", { class: "paper-sum" }, [
    h("p", {}, [h("small", { text: "제출할 인증서" }), h("b", { text: `${pieces(now.certificates)}개` }), h("span", { text: `제품 1톤당 ${tonnes(now.perTonne)}개` })]),
    h("p", {}, [h("small", { text: "인증서 비용" }), ...money(now.cost)]),
    h("p", {}, [h("small", { text: "제품 1톤당 비용" }), ...money(now.costPerTonne)]),
  ]);
}

function years(book, path, state) {
  const rows = series(book, path, state);
  const korean = Boolean(amount(state.won));
  return table(["수입 연도", num("CBAM 계수"), num("내재배출량(톤당)"), num("무상할당 조정(톤당)"), num("인증서(개)"), num("비용(유로)"), korean ? num("원화 환산") : null].filter(Boolean),
    rows.map((row) => h("tr", { class: row.year === state.year ? "calc-now" : null }, [
      h("td", { text: `${row.year}년${row.assumed.benchmark || row.assumed.cscf ? " *" : ""}` }), cell(percent(row.factor)), cell(tonnes(row.embedded)), cell(tonnes(row.allocation)), cell(pieces(row.certificates)), cell(euros(row.cost)),
      korean ? cell(inWon(row.cost, state.won) || "0원") : null,
    ])), "연도별 추정");
}

function together(book, items, state) {
  const found = basketRows(book, items);
  const lines = found.lines.filter((line) => line.row);
  if (lines.length < 2) return null;
  return h("section", {}, [
    h("h2", { text: `여러 품목 합산(${lines.length}개)` }),
    table(["품목", "신고 방법", num("수입 연도"), num("물량(톤)"), num("인증서(개)"), num("비용(유로)")], [
      ...lines.map(({ input, row }) => h("tr", {}, [h("td", { text: spaced(input.good.code) }), h("td", { text: method(input, row) }), cell(`${input.year}년`), cell(weight(input.tonnes || 0)), cell(pieces(row.certificates)), cell(euros(row.cost))])),
      h("tr", { class: "calc-basket-sum" }, [h("th", { scope: "row", colspan: "4", text: inWon(found.cost, state.won) ? `합계(${inWon(found.cost, state.won)})` : "합계" }), cell(pieces(found.certificates)), cell(euros(found.cost))]),
    ], "여러 품목 합산"),
  ]);
}

// 유의 사항: 이 추정에 해당하는 것만 적는다
function cautions(book, now, rows, state) {
  const text = (key) => (book.notes.find((note) => note.key === key) || {}).text;
  return [
    state.good.sector === "hydrogen" ? null : "한 해 동안 수입한 대상 품목(전력과 수소 제외)의 순중량 합계가 50톤을 넘지 않는 수입자는 CBAM 의무가 면제됩니다.",
    now.year >= 2027 || rows.some((row) => row.assumed.updated) ? "2027년 수입분부터는 개정된 CBAM 벤치마크가 적용될 예정이어서, 2027년 이후의 값은 현행 벤치마크로 계산한 참고용입니다." : null,
    rows.some((row) => row.assumed.benchmark || row.assumed.cscf) ? "* 2031년 이후의 벤치마크와 부문 간 보정계수는 정해지지 않아 2028~2030년 벤치마크와 보정계수 100%를 적용했습니다." : null,
    text("fee"),
    "입력한 값으로 계산한 추정이며, 실제 의무와 비용은 신고한 배출량과 EU의 결정에 따릅니다.",
  ].filter(Boolean);
}

// 찍을 한 장. ctx: { book, path, state, now(추정 결과), row(고른 기본값 행), items(담아 둔 추정들), price(가격의 이름), today("2026-12-26"), title(적은 이름) }
export function paper(ctx) {
  const { book, path, state, now, row, items, today, title } = ctx;
  const rows = series(book, path, state);
  return [
    h("header", {}, [
      h("div", {}, [h("h1", { text: TITLE }), title ? h("p", { class: "paper-name", text: title }) : null]),
      h("p", {}, [h("b", { text: "CBAM 규제동향" }), h("span", { text: document.baseURI.replace(/^https?:\/\//, "").replace(/#.*$/, "").replace(/\/$/, "") }), h("span", { text: `작성일 ${koreanDate(today)}` })]),
    ]),
    headline(now, state),
    h("section", {}, [h("h2", { text: "추정 조건" }), conditions(ctx)]),
    h("section", {}, [h("h2", { text: `제품 1톤의 계산(${now.year}년)` }), steps(book, now, state, row)]),
    h("section", {}, [h("h2", { text: "연도별 추정" }), years(book, path, state)]),
    together(book, items, state),
    h("section", { class: "paper-notes" }, [
      h("h2", { text: "유의 사항과 근거" }),
      h("ul", {}, cautions(book, now, rows, state).map((text) => h("li", { text }))),
      h("p", { text: `근거: ${book.sources.map((source) => source.text).join(", ")}. 자료 기준일 ${book.asOf}.` }),
    ]),
  ];
}

// 화면에 놓는 줄: 적을 이름과 인쇄 단추. holder는 찍을 한 장이 들어갈 자리, draw는 그때의 값으로 한 장을 짓는 함수(적은 이름을 받는다)
export function printBar(holder, draw) {
  const name = h("input", { id: "calc-paper-name", type: "text", maxlength: "60", autocomplete: "off", placeholder: "예: 2026년 수입분 검토용" });
  const go = () => {
    fill(holder, ...draw(name.value.trim()).filter(Boolean));
    const page = document.documentElement;
    const ends = ["afterprint", "hashchange"];   // 인쇄가 끝났음을 알리지 않는 브라우저에서도 다른 화면으로 옮기면 걷는다
    const done = () => { delete page.dataset.paper; holder.replaceChildren(); for (const name of ends) window.removeEventListener(name, done); };
    page.dataset.paper = "";
    for (const name of ends) window.addEventListener(name, done);
    try { window.print(); } catch (error) { done(); }
  };
  return h("form", { class: "calc-print", onsubmit: (event) => { event.preventDefault(); go(); } }, [
    h("label", { class: "field", for: "calc-paper-name" }, [h("span", { text: "문서 이름(선택)" }), name]),
    h("button", { type: "submit", class: "btn" }, [icon("download", 15), h("span", { text: "요약본 인쇄 또는 PDF 저장" })]),
    h("p", { class: "count", text: "결과, 조건, 계산 내역, 연도별 추정을 A4 요약본으로 정리합니다." }),
  ]);
}
