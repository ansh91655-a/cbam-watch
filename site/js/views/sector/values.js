// 부문별 모아 보기의 '기본값과 벤치마크' 화면(#sector-<부문>.values): 그 부문 품목마다 법령이 정한 내재배출량의 기본값과 CBAM 벤치마크의 표.
// 줄은 js/sector/values.js가 비용 추정의 자료에서 만들고, 여기에서는 찾기, 더 보기, 줄 펼치기, 내려받기를 다룬다.
import { tonnes, percent } from "../../calc/numbers.js";
import { spaced } from "../../cn/names.js";
import { markedUp, splitByPeriod } from "../../cn/sheet.js";
import { figureNode } from "../../figure/figure.js";
import { markupText } from "../../sector/facts.js";
import { csv, filterRows, PAGE, routeRows, summary, valueRows } from "../../sector/values.js";
import { h, pill, table } from "../../ui/dom.js";
import { count } from "../../ui/format.js";
import { goodName, shortName } from "../../ui/goodname.js";
import { icon } from "../../ui/icons.js";
import { saveCsv } from "../../ui/save.js";
import { stackable } from "../../ui/stack.js";

const ORIGIN = { kr: "대한민국", other: "그 밖의 나라와 영역" };
const UNIT = "제품 1톤당 tCO2e";

const none = () => [h("span", { "aria-hidden": "true", text: "–" }), h("span", { class: "sr", text: "값 없음" })];
const num = (value) => h("td", { class: "num" }, value === null || value === undefined ? none() : tonnes(value));

// 펼친 줄: 마크업을 더한 값, 생산경로마다의 벤치마크, 이어 가는 곳
function detail(book, good, row, spans) {
  const pair = good.defaults.find((one) => String(one.row.shown).replace(/\s/g, "") === row.shown && one.route === row.route) || good.defaults[0];
  const marked = markedUp(book, good.sector, row.total);
  const routes = routeRows(book, good, pair);
  const split = splitByPeriod(routes);
  const head = split
    ? ["생산경로", ...spans.map((span) => ({ text: `기본 벤치마크(B열) ${span}`, num: true })), ...spans.map((span) => ({ text: `공정 벤치마크(A열) ${span}`, num: true }))]
    : ["생산경로", { text: "기본 벤치마크(B열)", num: true }, { text: "공정 벤치마크(A열)", num: true }];
  const cells = (values) => (split ? values : values.slice(0, 1)).map(num);
  const used = routes.filter((one) => one.used).length;
  return h("div", { class: "sv-detail" }, [
    h("div", { class: "sv-block" }, [
      h("p", { class: "sv-label", text: "품목" }),
      goodName(good, "p", "sv-fullname"),
      h("p", { class: "sv-label", text: "기본값 표의 항목" }),
      h("p", {}, [h("span", { class: "cn-code", text: spaced(row.shown) }), h("span", { class: "sv-origin", text: ORIGIN[row.origin] || row.origin })]),
      h("p", { class: "sv-rowtext", lang: "en", text: row.rowText }),
      marked.length ? h("p", { class: "sv-label", text: "총배출량에 마크업을 더한 값(기본값 신고 적용값)" }) : null,
      marked.length ? h("dl", { class: "sv-marked" }, marked.map((one) => h("div", {}, [h("dt", { text: `${one.year}년${one.onward ? "부터" : ""} ${percent(one.rate)}` }), h("dd", { text: tonnes(one.value) })]))) : null,
    ]),
    h("div", { class: "sv-block" }, [
      h("p", { class: "sv-label", text: "CBAM 벤치마크" }),
      stackable(table(head, routes.map((one) => h("tr", {}, [
        h("th", { scope: "row" }, [h("span", { text: one.route ? `(${one.route}) ${one.name}` : "생산경로 구분 없음" }), one.used && routes.length > 1 ? pill("기본값 신고 적용값", "ok") : null]),
        ...cells(one.b), ...cells(one.a),
      ])), `${spaced(good.code)}의 CBAM 벤치마크`)),
      used > 1 ? h("p", { class: "count", text: "기본값으로 신고할 때는 표시된 두 생산경로의 B열 값 중 큰 값을 적용합니다." }) : null,
    ]),
    h("p", { class: "sv-links" }, [
      h("a", { class: "btn", href: `#cn-${good.code}` }, [icon("search", 15), h("span", { text: "품목 종합 정보" })]),
      h("a", { class: "btn", href: `#countries-${good.code}` }, [icon("countries", 15), h("span", { text: "국가별 기본값 비교" })]),
      h("a", { class: "btn", href: `#calc-${good.code}` }, [icon("emissions", 15), h("span", { text: "이 품목으로 비용 추정" })]),
    ]),
  ]);
}

// 표의 한 줄과, 그 줄을 펼치는 단추. 펼친 줄은 처음 누를 때 만든다.
function line(book, row, index, columns, spans) {
  const good = book.goods.find((one) => one.code === row.code);
  const id = `sv-${row.code}-${index}`;
  const more = h("button", { type: "button", class: "sv-more", "aria-expanded": "false", "aria-controls": id, "aria-label": `${spaced(row.code)} 자세히 보기` }, [h("span", { text: "자세히" }), icon("next", 14)]);
  const main = h("tr", {}, [
    h("td", {}, [h("a", { class: "cn-code", href: `#cn-${row.code}`, title: "품목 종합 정보 보기", text: spaced(row.code) }),
      row.split ? h("span", { class: "count", text: `세부 품목 ${spaced(row.shown)}` }) : null]),
    h("td", {}, [shortName(row.split ? { text: row.rowText } : row, "span", "sv-name"), row.origin !== "kr" ? pill("그 밖의 나라와 영역의 값", "warn") : null]),
    num(row.direct), columns.indirect ? num(row.indirect) : null, num(row.total),
    num(row.benchmark[0]), columns.periods ? num(row.benchmark[1]) : null,
    h("td", {}, row.route ? h("span", { text: `(${row.route}) ${row.routeName}` }) : none()),
    h("td", { class: "sv-open" }, more),
  ]);
  const extra = h("tr", { class: "sv-extra", id, hidden: "" }, h("td", { colspan: String(main.children.length) }));
  more.addEventListener("click", () => {
    const open = more.getAttribute("aria-expanded") !== "true";
    if (open && !extra.firstChild.firstChild) extra.firstChild.append(detail(book, good, row, spans));
    more.setAttribute("aria-expanded", String(open));
    extra.hidden = !open;
  });
  return [main, extra];
}

function download(book, sector) {
  saveCsv(`cbam-default-values-benchmarks-${sector.key}-${book.asOf || ""}.csv`, csv(book, sector.key));
}

// 값의 표가 없는 부문(전력): 기본값이 품목이 아니라 나라마다 정해져 있다
function unpriced(sector) {
  return h("section", { class: "panel sv-none", "aria-labelledby": "h-sector-values" }, [
    h("h2", { id: "h-sector-values", text: "기본값과 CBAM 벤치마크" }),
    h("p", { text: `${sector.name}의 기본값은 품목별이 아닌 국가별로 정해져 있습니다. 기본값 이행규정 (EU) 2025/2621의 부속서 III에 EU로 전력을 보내는 국가의 값이 있으며, 대한민국은 포함되어 있지 않습니다. 무상할당 조정에 적용하는 CBAM 벤치마크도 이 부문에는 없습니다.` }),
    h("p", { class: "sv-links" }, [
      h("a", { class: "btn", href: "#pdf-32025R2621.p9" }, [icon("file", 15), h("span", { text: "부속서 III를 PDF로 보기" })]),
      h("a", { class: "btn", href: "#law-32025R2621" }, [icon("law", 15), h("span", { text: "기본값 이행규정 본문 보기" })]),
    ]),
  ]);
}

// 간접배출량을 전력 사용량으로 산정할 때 곱하는 대한민국의 전력 배출계수: 수입 연도에 따라 다른 표의 값이다
function gridNote(book) {
  const grid = book.grid || [];
  const span = (one, index) => (index < grid.length - 1 ? `${grid[index + 1].from - 1 > one.from ? `${one.from}~${grid[index + 1].from - 1}` : one.from}년 수입분` : `${one.from}년 수입분부터`);
  return h("p", {}, [
    h("span", { text: "간접배출량을 전력 사용량으로 산정할 때는 원산지의 전력 배출계수를 곱합니다. 대한민국의 기본값(부속서 II)은 " }),
    ...grid.flatMap((one, index) => [index ? h("span", { text: ", " }) : null, h("a", { href: one.href, text: `${span(one, index)} ${one.value}tCO2eq/MWh` })]).filter(Boolean),
    h("span", { text: "입니다." }),
  ]);
}

// 품목군마다 기본값이 어디에 모여 있는지의 그림. 품목이 하나뿐인 부문에는 두지 않는다.
const distribution = (sector, goods) => (goods > 1 ? figureNode({
  kind: "spread", origin: "kr", sector: sector.key, title: `${sector.name} 품목군별 기본값의 분포`,
  note: "점 하나가 품목 하나이며 세로선은 중앙값입니다. 대한민국의 총배출 기본값(마크업을 더하기 전)이고, 대한민국 값이 없는 품목은 포함하지 않았습니다.",
}, "sector-spread") : null);

// book은 비용 추정의 자료를 편 것(js/calc/compute.js의 unpack), sector는 부문별 자료의 한 부문
export function valuesView(book, sector) {
  const all = valueRows(book, sector.key);
  if (!all.length) return unpriced(sector);
  const facts = summary(book, sector.key);
  const spans = (book.periods || []).map((one) => `${one.from}~${one.to}년`);
  const short = (book.periods || []).map((one) => `${one.from}~${String(one.to).slice(2)}년`);   // 표의 머리에 적는 짧은 꼴(2026~27년)
  const columns = { indirect: facts.indirect > 0, periods: all.some((row) => row.benchmark[0] !== row.benchmark[1]) };
  const state = { text: "", shown: PAGE };

  const body = h("tbody");
  const head = ["CN 코드", "품목", { text: "직접배출 기본값", num: true }, columns.indirect ? { text: "간접배출 기본값", num: true } : null, { text: "총배출 기본값", num: true },
    { text: columns.periods ? `벤치마크 ${short[0]}` : "벤치마크", num: true }, columns.periods ? { text: `벤치마크 ${short[1]}`, num: true } : null, "생산경로", { text: "상세" }].filter(Boolean);
  const wrap = stackable(table(head, [], `${sector.name} 품목의 기본값과 CBAM 벤치마크`), { wideLast: true });
  wrap.querySelector("tbody").replaceWith(body);
  wrap.classList.add("sv-table");
  const tally = h("p", { class: "count sv-tally", role: "status" });
  const moreButton = h("button", { type: "button", class: "btn sv-next" });
  const allButton = h("button", { type: "button", class: "btn sv-next", text: "모두 보기" });
  const pager = h("p", { class: "sv-pager" }, [moreButton, allButton]);

  function draw() {
    const found = filterRows(all, state.text);
    const visible = found.slice(0, state.shown);
    body.replaceChildren(...visible.flatMap((row, index) => line(book, row, index, columns, spans)));
    // 좁은 화면에서 칸마다 이름을 붙인다(ui/stack.js가 하는 일을 새로 그린 줄에도 한다)
    const labels = [...wrap.querySelectorAll("thead th")].map((cell) => cell.textContent);
    for (const row of body.querySelectorAll("tr:not(.sv-extra)")) [...row.children].forEach((cell, index) => cell.setAttribute("data-label", labels[index] || ""));
    tally.textContent = state.text
      ? (found.length ? `검색 결과 ${count(found.length)}개 중 ${count(visible.length)}개 표시` : "일치하는 품목이 없습니다. 코드 앞자리나 품목명으로 검색해 주세요.")
      : `전체 ${count(found.length)}개 중 ${count(visible.length)}개 표시`;
    const left = found.length - visible.length;
    pager.hidden = left <= 0;
    moreButton.textContent = `${count(Math.min(PAGE, left))}개 더 보기`;
  }
  moreButton.addEventListener("click", () => { state.shown += PAGE; draw(); });
  allButton.addEventListener("click", () => { state.shown = all.length; draw(); });

  let waiting = 0;
  const find = h("input", { id: "sv-find", type: "search", placeholder: "예: 7208, 스테인리스, 전기로", autocomplete: "off", spellcheck: "false", oninput: (event) => {
    clearTimeout(waiting);
    waiting = setTimeout(() => { state.text = event.target.value; state.shown = PAGE; draw(); }, 160);
  } });

  const markups = markupText(facts.markups);
  const section = h("section", { class: "stack sector-sec sv", "aria-labelledby": "h-sector-values" }, [
    h("div", { class: "sec-head" }, [h("h2", { id: "h-sector-values", text: "기본값과 CBAM 벤치마크" }), h("a", { href: `#calc`, text: "인증서 비용 추정" })]),
    h("p", { class: "sector-lead", text: `${sector.name} 품목 ${count(facts.goods)}개(8자리 CN 코드)의 내재배출량 기본값과 CBAM 벤치마크입니다. 값은 법령의 표와 같으며 단위는 ${UNIT}입니다. 국문 품목명은 참고 번역이며, 품목의 정확한 범위는 영문 원문을 기준으로 확인해 주세요.` }),
    h("dl", { class: "sector-facts sv-facts" }, [
      h("div", {}, [h("dt", { text: "기본값 적용 국가" }), h("dd", { text: facts.other ? `대한민국 ${count(facts.korea)}개, 그 밖의 나라와 영역 ${count(facts.other)}개` : "대한민국" })]),
      markups ? h("div", {}, [h("dt", { text: "기본값에 적용되는 마크업" }), h("dd", { text: markups })]) : null,
      h("div", {}, [h("dt", { text: "벤치마크의 생산 연도" }), h("dd", { text: spans.join(", ") })]),
      h("div", {}, [h("dt", { text: "생산경로가 구분되는 품목" }), h("dd", { text: facts.routed ? `${count(facts.routed)}개` : "없음" })]),
    ]),
    distribution(sector, facts.goods),
    h("div", { class: "sv-tools" }, [
      h("label", { class: "field sv-find", for: "sv-find" }, [h("span", { text: "표 내 검색" }), find]),
      tally,
      h("button", { type: "button", class: "btn sv-save", onclick: () => download(book, sector) }, [icon("download", 15), h("span", { text: "표 내려받기(CSV)" })]),
    ]),
    wrap,
    pager,
    h("div", { class: "sv-notes" }, [
      h("p", { text: "기본값은 대한민국 값입니다. 대한민국 값이 없는 품목은 법령에 따라 '그 밖의 나라와 영역'의 값을 적용하고 별도로 표시했습니다. 기본값으로 신고할 때는 총배출 기본값에 해당 연도의 마크업을 더한 값을 적용합니다." }),
      h("p", { text: `표의 벤치마크는 기본값으로 신고할 때 적용하는 값(기본값 표에 표시된 생산경로의 B열 값)입니다. '자세히'를 선택하면 생산경로별 B열과 A열 값을 모두 확인할 수 있습니다. A열은 실제배출량으로 신고할 때 적용하는 생산공정의 벤치마크입니다.${columns.indirect ? "" : " 이 부문은 직접배출량만 산정하므로 간접배출 기본값은 표시하지 않습니다."}` }),
      columns.indirect ? gridNote(book) : null,
      h("p", { class: "sv-sources" }, [
        h("span", { text: "근거: " }),
        h("a", { href: "#law-32026R1740", text: "기본값 이행규정 부속서 I(정정 규정 (EU) 2026/1740의 표)" }), h("span", { text: " · " }),
        h("a", { href: "#pdf-32026R1740.p5", text: "대한민국의 표를 PDF로 보기" }), h("span", { text: " · " }),
        h("a", { href: "#law-32025R2620", text: "무상할당 조정 이행규정 (EU) 2025/2620 부속서" }), h("span", { text: " · " }),
        h("a", { href: "#pdf-32025R2620", text: "PDF로 보기" }),
        book.asOf ? h("span", { text: ` · 자료 기준일 ${book.asOf}` }) : null,
      ]),
    ]),
  ]);
  draw();
  return section;
}
