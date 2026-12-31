// 국가별 기본값 비교. 품목을 고르면 원산지 국가마다 적용되는 기본값과, 그 값으로 신고할 때의 인증서 수(제품 1톤당)를 비교한다.
// 셈은 js/countries/compare.js가 하고, 값은 법령의 나라별 표(data/countries.json)와 인증서 비용 추정의 자료(data/calc.json, data/factor.json)에서 온다.
// 비교할 국가의 칸은 countries/pick.js, 막대는 bars.js, 개정으로 값이 바뀐 국가는 revised.js, 분포는 spread.js, 전체 표는 list.js가 짓는다.
// 품목을 고르기 전에는 예시 품목 하나의 값을 보인다(state.sample). 품목을 찾는 칸은 그대로 두고, 품목을 고르면 예시가 걷힌다.
// 주소: #countries, #countries-<품목 코드>, #countries-<품목 코드>.<나라의 부호들을 -로 이은 것>(처음 화면의 나라들과 다를 때).
// 예시 품목을 보면서 나라만 바꾸면 품목 코드 없이 #countries-.<나라들>로 적는다(고르지 않은 품목이 고른 것으로 되살아나지 않게).
import { unpack as unpackEu } from "../calc/compute.js";
import { examplesIn } from "../calc/examples.js";
import { chosen, HOME, rows, unpack } from "../countries/compare.js";
import * as data from "../data.js";
import { bookFigure } from "../figure/book.js";
import { rename } from "../router.js";
import { band } from "../ui/band.js";
import { empty, fill, h } from "../ui/dom.js";
import { koreanDate } from "../ui/format.js";
import { groupTabs } from "../ui/tabs.js";
import { unloaded } from "../ui/unloaded.js";
import { row, seg } from "./calc/fields.js";
import { notesPanel } from "./calc/notes.js";
import { picker, spaced } from "./calc/picker.js";
import { barsPanel } from "./countries/bars.js";
import { listPanel } from "./countries/list.js";
import { countryFields } from "./countries/pick.js";
import { revisedPanel } from "./countries/revised.js";
import { spreadPanel } from "./countries/spread.js";
import { summary } from "./countries/summary.js";

const YEARS = [2026, 2027, 2028];   // 마크업이 해마다 달라지는 해. 그 뒤에는 2028년의 마크업이 계속 적용된다
const METRICS = [["value", "기본값"], ["certificates", "인증서 수"]];
const KEY = "cbam-countries";

// 고른 조건을 이 탭에 남겨 두었다가 되살린다(품목과 나라는 주소에 있다). 남기지 못해도 화면은 그대로 쓸 수 있다.
function recall() {
  try {
    const saved = JSON.parse(sessionStorage.getItem(KEY) || "{}");
    return { metric: METRICS.some(([key]) => key === saved.metric) ? saved.metric : "value", year: YEARS.includes(saved.year) ? saved.year : null };
  } catch (error) {
    return { metric: "value", year: null };
  }
}

function remember({ metric, year }) {
  try { sessionStorage.setItem(KEY, JSON.stringify({ metric, year })); } catch (error) { /* 남기지 못해도 된다 */ }
}

export async function render(main, arg) {
  const [raw, rawEu, factorBook] = await Promise.all([data.countries(), data.calc(), data.factor(), data.figures()]);
  const head = band("국가별 기본값 비교", "품목을 선택하면 원산지 국가별 내재배출량 기본값과 제품 1톤당 제출할 인증서 수를 비교할 수 있습니다.", groupTabs("countries"), "countries");
  if (!raw || !(raw.countries || []).length || !(rawEu.goods || []).length || !factorBook.paths.length) {
    fill(main, head, unloaded("비교에 필요한 자료를"));
    return;
  }
  const book = unpack(raw);
  const eu = unpackEu(rawEu);
  const path = factorBook.paths[0];   // 현행 지침의 CBAM 계수
  const [askedCode, askedCountries] = String(arg || "").split(".");
  const code = askedCode.replace(/\D/g, "");
  const kept = recall();
  const thisYear = Math.min(Math.max(new Date().getFullYear(), YEARS[0]), YEARS[YEARS.length - 1]);
  const state = {
    good: eu.goods.find((good) => good.code === code) || null, choice: 0, metric: kept.metric, year: kept.year || thisYear,
    picked: chosen(book, askedCountries ? askedCountries.toUpperCase().split("-") : book.compare),
  };
  let typed = state.good ? "" : code;
  // 고른 품목이 없으면 예시 품목을 놓는다. 주소에 품목이 정해지지 않는 코드가 적혀 있으면 찾는 칸에 그 코드가 남으므로 예시를 두지 않는다
  const sampleOf = () => (state.good || typed ? null : examplesIn(eu.goods)[0] || null);
  state.sample = sampleOf();
  if (state.sample) state.good = state.sample.good;
  const first = chosen(book, book.compare).join("-");
  const box = h("section", { class: "cn-box calc-box", "aria-label": "비교 조건" });
  box.addEventListener("input", (event) => { if (event.target.id === "countries-q") typed = event.target.value; });   // 조건을 바꿔 칸을 다시 그려도 찾던 말이 남게
  const out = h("div", { class: "stack-l calc-out ct-out" });
  const said = h("p", { class: "sr", role: "status" });

  function address() {
    const picked = state.picked.join("-");
    const at = `${state.good && !state.sample ? state.good.code : ""}${picked === first ? "" : `.${picked}`}`;
    rename(at ? `#countries-${at}` : "#countries");
  }

  function show() {
    remember(state);
    if (!state.good) {
      said.textContent = "";
      fill(out, empty("품목을 선택하면 국가별 값이 표시됩니다."), bookFigure("defaults.tables", { wide: true, more: "해설서에서 자세히 보기" }));
      return;
    }
    const found = rows(book, eu, path, state);
    const facts = summary(found, state);
    if (said.textContent !== facts.said) said.textContent = facts.said;
    const ctx = { book, eu, state, found, toggle };
    fill(out, facts.node, barsPanel(ctx), revisedPanel(ctx), spreadPanel(ctx), listPanel(ctx));
  }

  // 나라를 비교에 더하거나 뺀다. from: 누른 단추를 다시 찾을 선택자(다시 그린 뒤 초점을 돌려 둔다)
  function toggle(country, from) {
    if (country === HOME) return;
    state.picked = state.picked.includes(country) ? state.picked.filter((one) => one !== country) : [...state.picked, country];
    address();
    draw(from);
  }

  function conditions() {
    const good = state.good;
    return [
      good.defaults.length > 1 ? row("세부 품목",
        seg("ct-choice", "세부 품목", good.defaults.map((one, index) => [index, one.row.text]), state.choice, (index) => { state.choice = index; show(); })) : null,
      row("비교할 값", [
        seg("ct-metric", "비교할 값", METRICS, state.metric, (metric) => { state.metric = metric; draw(`[data-seg="ct-metric:${metric}"]`); }),
        h("p", { class: "count", text: state.metric === "value" ? "법령의 표에 적힌 총배출 기본값(제품 1톤당 tCO2e)입니다." : "기본값에 마크업을 더하고 무상할당 조정을 뺀, 제품 1톤당 제출할 인증서 수입니다. 제3국에서 지불한 탄소가격은 반영하지 않았습니다." }),
      ]),
      row("수입 연도", seg("ct-year", "수입 연도", YEARS.map((year) => [year, `${year}년`]), state.year, (year) => { state.year = year; show(); })),
      countryFields(book, state, toggle, () => { state.picked = chosen(book, book.compare); address(); draw("#ct-add"); }),
    ];
  }

  function draw(focus) {
    fill(box,
      h("h2", { class: "calc-step", text: "품목과 조건" }),
      picker(eu.goods, state.sample ? null : state.good, (good) => {
        typed = "";
        Object.assign(state, { good, choice: 0, sample: null });
        state.sample = sampleOf();
        if (state.sample) state.good = state.sample.good;
        address();
        draw(good ? `[data-seg="ct-metric:${state.metric}"]` : "#countries-q");
      }, typed, { id: "countries-q" }),
      state.sample ? h("p", { class: "ct-sample" }, [h("span", { class: "pill", text: "예시 품목" }), h("b", { text: state.sample.name }), h("span", { class: "cn-code", text: spaced(state.good.code) }), h("span", { text: "품목을 선택하면 해당 품목의 값으로 바뀝니다." })]) : null,
      ...(state.good ? conditions() : []));
    show();
    const target = focus ? box.querySelector(focus) || out.querySelector(focus) : null;
    if (target) target.focus({ preventScroll: true });
  }

  fill(main, head, box, said, out, notesPanel("h-countries-notes", { items: book.notes,
    foot: `자료 기준일 ${koreanDate(book.asOf)}. 국가별 표 ${book.countries.length}개와 '${book.other.ko}' 표의 값은 법령에 적힌 그대로입니다.` }));
  draw();
}
