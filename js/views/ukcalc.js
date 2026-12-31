// 영국 CBAM 비용 추정. 품목과 수입 물량을 넣으면 영국 수입자가 낼 세액을 추정한다.
// 셈은 js/ukcalc/compute.js가 하고, 값은 영국 정부가 공표한 기본값 표와 분기별 요율(data/ukcalc.json)에서 온다.
// 넣는 칸은 품목이나 고르는 것(신고 방법, 수입 시기, 경감 여부)이 바뀔 때에만 다시 그리고, 값을 고칠 때에는 결과만 다시 그린다(글자를 넣는 동안 초점을 잃지 않게).
// 주소: #ukcalc, #ukcalc-<품목 코드>
import { unpack as unpackEu } from "../calc/compute.js";
import * as data from "../data.js";
import { bookFigure } from "../figure/book.js";
import { rename } from "../router.js";
import { exchangeOf, startQuarter, unpack } from "../ukcalc/compute.js";
import { band } from "../ui/band.js";
import { empty, fill, h } from "../ui/dom.js";
import { koreanDate, today } from "../ui/format.js";
import { groupTabs } from "../ui/tabs.js";
import { unloaded } from "../ui/unloaded.js";
import { field, numberInput, row, seg } from "./calc/fields.js";
import { notesPanel } from "./calc/notes.js";
import { picker, SECTOR } from "./calc/picker.js";
import { ukSamples } from "./calc/samples.js";
import { basketPanel } from "./ukcalc/basket.js";
import { europe } from "./ukcalc/europe.js";
import { pack, recall, remember, restore } from "./ukcalc/memory.js";
import { rateFields } from "./ukcalc/rate.js";
import { ratesPanel } from "./ukcalc/rates.js";
import { reliefFields } from "./ukcalc/relief.js";
import { resultBar } from "./calc/resultbar.js";
import { result } from "./ukcalc/result.js";

const MODES = [["default", "기본값으로 신고"], ["actual", "실제배출량으로 신고"]];

export async function render(main, arg) {
  const [raw, rawEu, factorBook, prices] = await Promise.all([data.ukcalc(), data.calc(), data.factor(), data.prices(), data.figures()]);
  const head = band("영국 CBAM 비용 추정", "품목과 수입 물량을 입력하면 영국 수입자가 납부할 CBAM 세액을 추정합니다. 2027년 1월 1일 이후 수입분부터 적용되며, 실제배출량과 탄소가격 경감도 반영할 수 있습니다.", groupTabs("ukcalc"), "ukcalc");
  if (!raw || !(raw.goods || []).length || !(raw.quarters || []).length) {
    fill(main, head, unloaded("추정에 필요한 자료를"));
    return;
  }
  const book = unpack(raw);
  const eu = (rawEu.goods || []).length && factorBook.paths.length ? { book: unpackEu(rawEu), path: factorBook.paths[0], prices } : null;
  const inEurope = new Set((rawEu.goods || []).map((good) => good[0]));
  const asked = String(arg || "").replace(/\D/g, "");
  const first = startQuarter(book, today());
  const fresh = () => ({
    good: null, mode: "default", intensity: "", tonnes: 100, quarter: first, rate: "",
    relief: { how: "none", entry: "effective", effective: "", headline: "", free: "", support: "", covered: "", rate: (exchangeOf(book, first) || { won: "" }).won },
  });
  // 주소에 품목이 없거나 남겨 둔 품목과 같으면 남겨 둔 조건을 되살린다. 다른 품목을 가리키면 처음의 조건에서 그 품목으로 시작한다.
  const wanted = book.goods.find((good) => good.code === asked) || null;
  const kept = recall(book);
  const basket = kept.basket;
  const state = kept.state && (!asked || kept.state.good === wanted) ? { ...fresh(), ...kept.state } : { ...fresh(), good: wanted };
  if (state.good && !asked) rename(`#ukcalc-${state.good.code}`);
  let typed = state.good ? "" : asked;
  const box = h("section", { class: "cn-box calc-box", "aria-label": "추정 조건" });
  const out = h("div", { class: "stack-l calc-out" });
  const bar = resultBar(out);
  const said = h("p", { class: "sr", role: "status" });   // 값을 고칠 때마다 결과 전체를 읽어 주면 길므로, 화면 낭독기에는 결과 한 줄만 알린다
  const structure = bookFigure("uk.rate-relief", { wide: true, more: "해설서에서 자세히 보기" });   // 결과가 나오기 전에 보이는 그림: 경매 가격에서 세액까지

  function basketView(canAdd) {
    const again = () => { show(); const add = out.querySelector(".calc-basket-add"); if (add) add.focus(); };
    return basketPanel({
      book, canAdd, items: basket.map((item) => restore(item, book)).filter(Boolean),
      onAdd: () => { basket.push(pack(state)); again(); },
      onDrop: (index) => { basket.splice(index, 1); again(); },
      onLoad: (index) => {
        Object.assign(state, fresh(), restore(basket[index], book));
        typed = "";
        rename(`#ukcalc-${state.good.code}`);
        draw("#ukcalc-tonnes");
      },
    });
  }

  function show() {
    remember(state, basket);
    if (!state.good) {
      said.textContent = "";
      bar.say(null);
      fill(out, ukSamples(book, state, choose) || empty("품목을 선택하면 추정 결과가 표시됩니다."), structure, ratesPanel(book, ""), basket.length ? basketView(false) : null);
      return;
    }
    const found = result(book, state);
    if (said.textContent !== found.said) said.textContent = found.said;
    bar.say(found.bar);
    fill(out, ...found.nodes, found.ready ? europe(book, state, eu) : null, ratesPanel(book, state.good.sector), basketView(found.ready));
  }

  // 품목을 고른 뒤에 보이는 칸들: 물량, 수입 시기, 요율, 신고 방법, 탄소가격 경감
  function conditions() {
    const good = state.good;
    const ctx = { book, state, sector: SECTOR[good.sector], show, draw };
    const set = (key) => (value) => { state[key] = value; show(); };
    return [
      h("div", { class: "calc-grid" }, [
        field("ukcalc-tonnes", "수입 물량(톤)", numberInput("ukcalc-tonnes", state.tonnes, set("tonnes")), "포장을 제외한 수입 시점의 중량입니다."),
        ...rateFields(ctx),
      ]),
      row("신고 방법", [
        seg("uk-mode", "신고 방법", MODES, state.mode, (mode) => { state.mode = mode; draw(mode === "actual" ? "#ukcalc-intensity" : `[data-seg="uk-mode:${mode}"]`); }),
        state.mode === "default" ? h("p", { class: "count", text: "영국 정부가 공표한 기본값으로 계산합니다. 원산지와 관계없이 품목별로 같은 값이 적용됩니다." }) : null,
      ]),
      state.mode === "actual" ? h("div", { class: "calc-grid" }, [
        field("ukcalc-intensity", "배출집약도(tCO2e/t)", numberInput("ukcalc-intensity", state.intensity, set("intensity"), { placeholder: `기본값 ${good.value}` }),
          "제품 1톤당 배출량으로 전구물질의 배출량을 포함합니다. 검증기관의 검증을 받은 값이어야 합니다."),
      ]) : null,
      reliefFields(ctx),
      h("div", { class: "calc-foot" }, [
        h("p", { class: "count", text: "입력한 값은 이 브라우저 탭에만 저장되며 서버로 전송되지 않습니다." }),
        h("button", { type: "button", class: "btn calc-reset", text: "초기화", onclick: () => {
          Object.assign(state, fresh());
          typed = "";
          rename("#ukcalc");
          draw("#ukcalc-q");
        } }),
      ]),
    ];
  }

  function choose(good) {
    typed = "";
    Object.assign(state, { good, intensity: "" });     // 품목이 바뀌면 그 품목에 딸린 값은 비운다. 물량, 시기, 탄소가격은 그대로 둔다
    state.relief.covered = "";
    rename(good ? `#ukcalc-${good.code}` : "#ukcalc");
    draw(good ? "#ukcalc-tonnes" : "#ukcalc-q");
  }

  // 넣는 칸을 다시 그린다. focus에 선택자를 주면 그 칸으로 초점을 옮긴다(다시 그리면서 초점이 사라지지 않게).
  function draw(focus) {
    fill(box,
      h("h2", { class: "calc-step", text: "품목과 조건" }),
      picker(book.goods, state.good, choose, typed, { id: "ukcalc-q", label: "품목(영국 품목 코드 8자리 또는 품목명)",
        more: (good) => (inEurope.has(good.code) ? { href: `#cn-${good.code}`, text: "EU CBAM의 품목 종합 정보 보기" } : null) }),
      ...(state.good ? conditions() : []));
    show();
    const target = focus ? box.querySelector(focus) : null;
    if (target) target.focus();
  }

  fill(main, head, box, said, out, notesPanel("h-ukcalc-notes", { formula: book.formula, items: book.notes,
    foot: `기본값은 ${koreanDate(book.goodsUpdated)}, 요율은 ${koreanDate(book.ratesUpdated)} 기준 자료입니다. 품목 ${book.goods.length}개의 국문 품목명은 참고 번역입니다. 품목의 정확한 범위는 영국 정부의 영문 표기를 기준으로 확인해 주세요.` }), bar.node);
  draw();
}
