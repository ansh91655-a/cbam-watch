// 영국 비용 추정의 여러 품목 합산. 지금의 추정을 목록에 담아 두고, 담은 추정들의 세액을 더해 보여 준다.
import { fixed, pounds, weight } from "../../calc/numbers.js";
import { basketRows } from "../../ukcalc/export.js";
import { csvText } from "../../ui/csv.js";
import { h, table } from "../../ui/dom.js";
import { shortName } from "../../ui/goodname.js";
import { icon } from "../../ui/icons.js";
import { saveCsv } from "../../ui/save.js";
import { spaced } from "../calc/picker.js";
import { inWon, quarterName } from "./result.js";

const method = (now) => [now.mode === "actual" ? "실제배출량" : "기본값", now.relief ? "탄소가격 경감" : ""].filter(Boolean).join(", ");

// ctx: { book, items(담아 둔 조건들), canAdd(지금의 추정을 담을 수 있는지), onAdd(), onLoad(자리), onDrop(자리) }
export function basketPanel({ book, items, canAdd, onAdd, onLoad, onDrop }) {
  const add = h("button", { type: "button", class: "btn calc-basket-add", disabled: !canAdd, onclick: onAdd }, [icon("check", 15), h("span", { text: "목록에 추가" })]);
  const head = h("div", { class: "sec-head" }, [h("h2", { id: "h-ukcalc-basket", text: "여러 품목 합산" }), add]);
  if (!items.length) {
    return h("section", { class: "panel calc-basket", "aria-labelledby": "h-ukcalc-basket" }, [
      head, h("p", { class: "count", text: "현재 추정을 목록에 추가하고 다른 품목을 이어서 추정하면 세액의 합계를 확인할 수 있습니다." }),
    ]);
  }
  const found = basketRows(book, items);
  const rows = found.lines.map(({ input, now }, index) => {
    const name = `${spaced(input.good.code)} ${quarterName(book, input)}`;
    return h("tr", {}, [
      h("td", {}, h("div", { class: "calc-basket-good" }, [h("span", { class: "cn-code", text: spaced(input.good.code) }), shortName(input.good, "span", "calc-good-text")])),
      h("td", { text: now ? method(now) : "추정 불가" }),
      h("td", { text: quarterName(book, input) }),
      h("td", { class: "num", text: now ? weight(now.tonnes) : "" }),
      h("td", { class: "num", text: now ? fixed(now.emissions, 1) : "" }),
      h("td", { class: "num", text: now ? pounds(now.due) : "" }),
      h("td", {}, h("div", { class: "calc-basket-acts" }, [
        h("button", { type: "button", class: "btn", "aria-label": `${name} 추정 불러오기`, text: "불러오기", onclick: () => onLoad(index) }),
        h("button", { type: "button", class: "btn", "aria-label": `${name} 추정 삭제`, text: "삭제", onclick: () => onDrop(index) }),
      ])),
    ]);
  });
  rows.push(h("tr", { class: "calc-basket-sum" }, [
    h("th", { scope: "row", colspan: "4", text: `합계(${items.length}개)` }),
    h("td", { class: "num", text: fixed(found.emissions, 1) }), h("td", { class: "num", text: pounds(found.due) }), h("td", {}),
  ]));
  const korean = inWon(book, found.due);   // 분기가 섞일 수 있어 가장 최근의 고시 환율로 바꾼다
  return h("section", { class: "panel calc-basket", "aria-labelledby": "h-ukcalc-basket" }, [
    head,
    table(["품목", "신고 방법", "수입 시기", { text: "물량(톤)", num: true }, { text: "내재배출량(tCO2e)", num: true }, { text: "납부할 세액(파운드)", num: true }, "관리"], rows, "추정 목록"),
    h("p", { class: "count", text: `품목별로 계산해 합산했습니다.${korean ? ` 합계는 원화로 ${korean}입니다.` : ""}` }),
    h("p", {}, h("button", { type: "button", class: "btn", onclick: () => saveCsv("uk-cbam-estimates.csv", csvText(found.rows)) }, [icon("download", 15), h("span", { text: "목록 내려받기(CSV)" })])),
  ]);
}
