// 전체 국가의 표. 처음에는 이 품목의 값이 있는 나라만 보여 주고, 이름으로 찾으면 값이 없는 나라도 적용하는 값과 함께 보여 준다.
import { fixed, tonnes } from "../../calc/numbers.js";
import { byValue, HOME } from "../../countries/compare.js";
import { sheet } from "../../countries/export.js";
import { csvText } from "../../ui/csv.js";
import { h, pill, table } from "../../ui/dom.js";
import { count } from "../../ui/format.js";
import { icon } from "../../ui/icons.js";
import { saveCsv } from "../../ui/save.js";
import { stackable } from "../../ui/stack.js";
import { spaced } from "../calc/picker.js";
import { routeName } from "./words.js";

const PAGE = 15;

export function listPanel(ctx) {
  const { book, eu, state, found, toggle } = ctx;
  const { good, metric, year } = state;
  const all = byValue(found.countries, metric);
  const own = all.filter((row) => row.own);
  const indirect = all.some((row) => row.indirect !== null);   // 간접배출량도 산정하는 품목(시멘트, 비료). 나머지는 직접배출이 곧 총배출이라 열을 나누지 않는다
  const routed = all.some((row) => row.route);
  const view = { text: "", shown: PAGE };
  const num = (text) => h("td", { class: "num", text });

  function line(row) {
    const on = state.picked.includes(row.code);
    const country = row.code !== book.other.code;
    return h("tr", { class: row.code === HOME ? "calc-now" : null }, [
      h("th", { scope: "row" }, [h("span", { class: "ct-country", text: row.ko }), row.own ? null : pill("그 밖의 나라와 영역의 값", "warn")]),
      indirect ? num(tonnes(row.direct)) : null, indirect ? num(row.indirect === null ? "-" : tonnes(row.indirect)) : null, h("td", { class: "num" }, h("b", { text: tonnes(row.total) })),
      num(tonnes(row.marked)), h("td", { class: "num" }, h("b", { text: fixed(row.certificates, 2) })), routed ? h("td", { class: "ct-route", text: routeName(eu, row.route) }) : null,
      h("td", { class: "ct-act" }, country && row.code !== HOME ? h("button", { type: "button", class: "btn ct-toggle", "aria-pressed": String(on), "aria-label": `${row.ko} ${on ? "비교에서 제외" : "비교에 추가"}`, "data-ct": row.code,
        onclick: () => toggle(row.code, `[data-ct="${row.code}"]`) }, [icon(on ? "check" : "plus", 13), h("span", { text: on ? "선택됨" : "비교" })]) : null),
    ]);
  }

  const head = ["국가", indirect ? { text: "직접배출", num: true } : null, indirect ? { text: "간접배출", num: true } : null, { text: "총배출 기본값", num: true }, { text: "마크업 포함", num: true }, { text: "1톤당 인증서", num: true }, routed ? "생산경로" : null, { text: "비교", num: true }].filter(Boolean);
  const wrap = stackable(table(head, [], `${spaced(good.code)}의 국가별 기본값`));
  const body = wrap.querySelector("tbody");
  const tally = h("p", { class: "count", role: "status" });
  const more = h("button", { type: "button", class: "btn", text: "모두 보기", onclick: () => { view.shown = all.length; draw(); } });

  function draw() {
    const words = view.text.trim().toLowerCase();
    const hits = words ? all.filter((row) => `${row.ko} ${row.en} ${row.code}`.toLowerCase().includes(words)) : own;
    const visible = hits.slice(0, view.shown);
    // 대한민국이 아직 안 보이는 차례에 있으면 맨 아래에 함께 보여 준다
    const home = !words && !visible.some((row) => row.code === HOME) ? hits.find((row) => row.code === HOME) : null;
    body.replaceChildren(...[...visible, home].filter(Boolean).map(line), ...(words || !found.other ? [] : [line(found.other)]));
    const labels = [...wrap.querySelectorAll("thead th")].map((cell) => cell.textContent);
    for (const row of body.querySelectorAll("tr")) [...row.children].forEach((cell, index) => cell.setAttribute("data-label", labels[index] || ""));
    const without = all.length - own.length;
    tally.textContent = words ? (hits.length ? `검색 결과 ${count(hits.length)}개국` : "표에 없는 국가입니다. '그 밖의 나라와 영역'의 값을 적용합니다.")
      : `값이 있는 ${count(own.length)}개국 중 ${count(visible.length)}개국 표시. 표에 이 품목의 값이 없는 ${count(without)}개국에는 '${book.other.ko}'의 값을 적용합니다.`;
    more.hidden = hits.length <= view.shown;
  }

  let waiting = 0;
  const find = h("input", { id: "ct-find", type: "search", placeholder: "예: 베트남, Türkiye", autocomplete: "off", spellcheck: "false", oninput: (event) => {
    clearTimeout(waiting);
    waiting = setTimeout(() => { view.text = event.target.value; draw(); }, 140);
  } });
  const pair = good.defaults[state.choice] || good.defaults[0];
  const save = h("button", { type: "button", class: "btn", onclick: () => saveCsv(`cbam-default-values-by-country-${String(pair.row.shown).replace(/\s/g, "")}-${year}.csv`, csvText(sheet(found, { good, text: pair.row.text, year }))) }, [icon("download", 15), h("span", { text: "CSV 내려받기" })]);
  draw();
  return h("section", { class: "stack ct-list", "aria-labelledby": "h-ct-list" }, [
    h("div", { class: "sec-head" }, [h("h2", { id: "h-ct-list", text: "전체 국가의 값" }), save]),
    h("p", { class: "sub calc-sub", text: `기본값의 단위는 tCO2e/t이고, 마크업과 1톤당 인증서는 ${year}년 수입분 기준입니다.${indirect ? " 법령의 표에 적힌 값 그대로이므로, 직접배출과 간접배출의 합이 총배출과 0.01가량 다른 경우가 있습니다." : " 직접배출량만 산정하는 품목이므로 직접배출과 총배출의 값이 같습니다."}` }),
    h("div", { class: "ct-tools" }, [h("label", { class: "field", for: "ct-find" }, [h("span", { text: "국가 검색" }), find]), tally]),
    wrap,
    more,
  ]);
}
