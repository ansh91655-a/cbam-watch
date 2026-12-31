// 영국 재무부가 공표한 부문별 요율의 표. 분기가 하나면 부문마다 막대로 크기를 비교하고, 여럿이면 분기를 열로 놓는다.
import { fixed } from "../../calc/numbers.js";
import { quarters } from "../../ukcalc/compute.js";
import { h, safeLink, table } from "../../ui/dom.js";
import { koreanDate } from "../../ui/format.js";
import { outMark } from "../../ui/outmark.js";
import { SECTOR } from "../calc/picker.js";

const SHOWN = 4;   // 한 번에 보여 주는 분기 수(최근 것부터)

// sector: 지금 고른 품목의 부문(그 줄을 돋보이게 한다)
export function ratesPanel(book, sector) {
  const rows = quarters(book).slice(-SHOWN);
  if (!rows.length) return null;
  const last = rows[rows.length - 1];
  const top = Math.max(...Object.values(last.rates));
  const keys = Object.keys(SECTOR).filter((key) => key in last.rates).sort((a, b) => last.rates[b] - last.rates[a]);
  const source = safeLink(book.pages.rates, "영국 정부의 요율 안내");
  if (source) source.append(outMark());
  return h("section", { class: "stack", "aria-labelledby": "h-ukcalc-rates" }, [
    h("div", { class: "sec-head" }, [h("h2", { id: "h-ukcalc-rates", text: "부문별 요율" }), source]),
    h("p", { class: "sub calc-sub", text: `영국 재무부가 분기마다 공표하는 tCO2e당 금액입니다. 직전 분기 영국 배출권 경매 가격의 평균에서 부문별 무상할당 비율만큼 낮춘 값입니다. ${last.label} 요율은 ${koreanDate(last.published)}에 공표되었습니다.` }),
    table(["부문", ...rows.map((row) => ({ text: `${row.label}(파운드)`, num: true }))], keys.map((key) => h("tr", { class: key === sector ? "calc-now" : null }, [
      h("td", { text: SECTOR[key] }),
      ...rows.map((row, at) => h("td", { class: at === rows.length - 1 ? "num calc-cost" : "num" }, [
        at === rows.length - 1 ? h("span", { class: "calc-mini", "aria-hidden": "true", style: `--share:${(row.rates[key] / top).toFixed(3)}` }) : null,
        h("b", { text: typeof row.rates[key] === "number" ? fixed(row.rates[key], 2) : "-" }),
      ])),
    ])), "부문별 요율"),
  ]);
}
