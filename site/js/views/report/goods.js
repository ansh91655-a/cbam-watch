// 품목별 입력 항목: CN 코드나 품목 이름을 넣으면 양식이 그 품목에 대해 무엇을 묻는지(권장 생산공정, 간접배출량, 기능단위, 생산경로, 추가 정보)를 보여 준다.
// 찾는 일은 js/report/goods.js가 하고, 자료는 양식의 품목 목록에서 뽑은 것이다(tools/publish/report/goods.py).
import { spaced } from "../../cn/names.js";
import { GASES, INDIRECT } from "../../report/labels.js";
import { facts, look } from "../../report/goods.js";
import { hrefOf } from "../../report/place.js";
import { rename } from "../../router.js";
import { empty, fill, h } from "../../ui/dom.js";
import { count } from "../../ui/format.js";
import { icon } from "../../ui/icons.js";
import { typeHint } from "../../ui/typehint.js";
import { head, sheetLinks } from "./marks.js";

const EXAMPLES = ["7318 15", "7208", "7601", "2523 29 00", "3102 10", "암모니아", "수소"];
const LIMIT = 40;   // 한 번에 보여 주는 코드의 수
const SECTOR_ICON = { cement: "cement", hydrogen: "hydrogen", fertilisers: "fertilisers", steel: "steel", aluminium: "aluminium", electricity: "electricity" };
const eight = (code) => code.slice(0, 8);

const both = (ko, en) => [h("span", { text: ko }), h("small", { lang: "en", text: en })];
const list = (rows) => h("ul", { class: "rep-pairs" }, rows.map((row) => h("li", {}, both(row.ko, row.en))));

// 품목 하나의 카드. letters는 벤치마크 유형의 글자, routeNames는 그 글자의 국문 이름(비용 추정의 자료와 같은 것)
function card(one, goods, routeNames) {
  const about = facts(one, goods);
  const typed = about.params.filter((row) => !row.auto);
  const rows = [
    ["품목군", "D 시트", both(about.category, about.categoryEn)],
    ["권장 생산공정", "E 시트", [h("span", { text: about.bubble ? `${about.group}(버블접근법을 적용하면 '${about.bubble}' 묶음)` : about.group }), h("small", { lang: "en", text: about.groupEn })]],
    ["생산경로", "E 시트", about.routes.length > 1 ? list(about.routes) : [h("span", { text: "일반 생산경로 하나만 있습니다." }), h("small", { lang: "en", text: (about.routes[0] || {}).en || "" })]],
    ["간접배출량", "H 시트", [h("b", { text: INDIRECT[about.indirect].name }), h("span", { text: INDIRECT[about.indirect].text })]],
    ["이산화탄소 외 온실가스", "B 시트", h("span", { text: about.gases.length ? `${about.gases.map((gas) => GASES[gas]).join(", ")}도 모니터링합니다.` : "해당 없음" })],
    ["기능단위", "I 시트", h("span", { text: about.unit || "제품 1 t" })],
    ["벤치마크 유형", "I 시트", about.letters.length ? h("ul", { class: "rep-pairs" }, about.letters.map((mark) => h("li", {}, [h("b", { text: mark }), h("span", { text: routeNames[mark] || "" })]))) : h("span", { text: "유형 구분이 없습니다." })],
    ["제품의 추가 정보", "I 시트", typed.length ? list(typed) : h("span", { text: about.params.length ? "직접 입력하는 추가 정보가 없습니다. 클링커 계수는 자동으로 계산됩니다." : "추가로 입력하는 정보가 없습니다." })],
  ];
  return h("article", { class: "rep-good", "data-sector": about.sector }, [
    h("div", { class: "rep-good-head" }, [
      h("span", { class: "chipicon" }, icon(SECTOR_ICON[about.sector] || "file", 22)),
      h("div", {}, [h("h3", { text: one.shown }), h("p", { lang: "en", text: one.en })]),
      h("span", { class: "pill", text: about.sectorName }),
    ]),
    h("dl", { class: "rep-facts" }, rows.map(([name, where, value]) => h("div", {}, [h("dt", {}, [h("span", { text: name }), h("small", { text: where })]), h("dd", {}, value)]))),
    h("p", { class: "rep-good-links" }, [
      h("a", { href: `#cn-${eight(one.code)}` }, [icon("next", 14), h("span", { text: "품목 종합 정보" })]),
      about.sector === "electricity" ? null : h("a", { href: `#calc-${eight(one.code)}` }, [icon("next", 14), h("span", { text: "인증서 비용 추정" })]),
      h("a", { href: `#sector-${about.sector}` }, [icon("next", 14), h("span", { text: `부문별 정보: ${about.sectorName}` })]),
    ]),
    sheetLinks(["d", "e", "i", "j"]),
  ]);
}

const codeLink = (one) => h("li", {}, [h("a", { class: "cn-code", href: hrefOf("goods", one.code), text: one.shown }), h("span", { lang: "en", text: one.en })]);

function many(rows, title) {
  return h("div", { class: "rep-many" }, [
    h("p", { class: "count", text: title }),
    h("ul", { class: "cn-list" }, rows.slice(0, LIMIT).map(codeLink)),
    rows.length > LIMIT ? h("p", { class: "count", text: `이 밖에 ${count(rows.length - LIMIT)}개가 더 있습니다. 코드를 더 입력하면 범위가 좁혀집니다.` }) : null,
  ]);
}

function result(text, goods, routeNames) {
  const found = look(text, goods);
  if (found.state === "empty") return [];
  if (found.state === "short") return [empty("코드를 4자리 이상 입력해 주세요.")];
  if (found.state === "one") return [card(found.codes[0], goods, routeNames)];
  if (found.loose) return [many(found.codes, `입력한 코드는 양식의 목록에 없어 앞 6자리(${spaced(found.query)})가 같은 코드 ${count(found.codes.length)}개를 표시합니다. 7자리부터는 국가별로 코드가 다르므로 수입자에게 EU의 CN 코드를 확인해 주세요.`)];
  if (found.state === "many") return [many(found.codes, `'${spaced(found.query)}'에 해당하는 코드 ${count(found.codes.length)}개입니다. 코드를 선택하면 입력 항목을 볼 수 있습니다.`)];
  if (found.state === "names") return found.groups.map((group) => many(group.codes, `${group.ko}: 코드 ${count(group.codes.length)}개`));
  const code = /^\d{4,}$/.test(found.query);
  return [h("div", { class: "empty" }, [
    h("p", { text: code ? "양식의 품목 목록에 없는 코드입니다. 양식은 목록에 없는 코드를 CBAM 대상이 아닌 것으로 안내합니다." : "해당하는 품목을 찾지 못했습니다. CN 코드로 다시 입력해 주세요." }),
    code ? h("p", {}, h("a", { href: `#cn-${eight(found.query)}`, text: "품목 코드 조회에서 확인" })) : null,
  ])];
}

// 부문마다 권장 생산공정과 그에 드는 코드
function shelf(goods) {
  return h("section", { class: "stack", "aria-labelledby": "h-rep-shelf" }, [
    head("h-rep-shelf", "부문별 권장 생산공정과 품목", h("span", { class: "count", text: `CN 코드 ${count(goods.codes.length)}개` })),
    h("p", { class: "sec-lead", text: "양식의 품목 목록에 있는 권장 생산공정과 그에 해당하는 CN 코드입니다. 코드를 선택하면 입력 항목을 볼 수 있습니다." }),
    ...goods.sectors.map(([key, name]) => {
      const mine = goods.groups.filter((group) => group.sector === key);
      const size = mine.reduce((sum, group) => sum + group.codes.length, 0);
      return h("details", { class: "cn-sector" }, [
        h("summary", {}, [h("span", { class: "chipicon" }, icon(SECTOR_ICON[key] || "file", 18)), h("strong", { text: name }), h("span", { class: "count", text: `생산공정 ${mine.length}개, 코드 ${count(size)}개` })]),
        h("div", { class: "rep-groups" }, mine.map((group) => h("section", {}, [
          h("h3", {}, [h("span", { text: group.ko }), h("small", { lang: "en", text: group.en })]),
          h("p", { class: "rep-codes" }, group.codes.map((one) => h("a", { href: hrefOf("goods", one.code), title: one.en, text: one.shown }))),
        ]))),
      ]);
    }),
  ]);
}

export function goodsPage(goods, routeNames, asked) {
  const out = h("div", { class: "cn-result", "aria-live": "polite" });
  const input = h("input", { type: "search", id: "rep-code", autocomplete: "off", spellcheck: "false", enterkeyhint: "search", value: /^\d+$/.test(asked) ? spaced(asked) : asked, placeholder: `예: ${EXAMPLES[0]}` });
  const show = () => fill(out, ...result(input.value, goods, routeNames));
  // 주소에 찾은 코드를 남겨 두면 되돌아왔을 때와 링크를 보냈을 때 같은 결과가 보인다
  const keep = () => {
    const found = look(input.value, goods);
    rename(hrefOf("goods", found.state === "one" ? found.codes[0].code : (found.state === "many" ? found.query : "")));
  };
  input.addEventListener("input", () => { show(); keep(); });
  typeHint(input, "예: ", EXAMPLES);
  show();
  return [
    h("section", { class: "stack", "aria-labelledby": "h-rep-goods" }, [head("h-rep-goods", "품목별 입력 항목"),
      h("p", { class: "sec-lead", text: "CN 코드나 품목 이름을 입력하면 양식에서 그 품목에 대해 입력하거나 확인할 내용을 표시합니다." }),
    h("div", { class: "cn-box" }, [
      h("form", { class: "cn-form", role: "search", onsubmit: (event) => { event.preventDefault(); show(); keep(); } }, [
        h("label", { class: "field", for: "rep-code" }, [h("span", { text: "CN 코드 또는 품목 이름" }), input]),
        h("button", { class: "btn btn-primary", type: "submit" }, [icon("search", 16), h("span", { text: "조회" })]),
      ]),
      h("p", { class: "cn-examples" }, [h("span", { text: "예시" }), ...EXAMPLES.map((text) => h("button", { class: "pill", type: "button", text, onclick: () => { input.value = text; show(); keep(); } }))]),
      out,
    ])]),
    shelf(goods),
    h("p", { class: "prep-note", text: "양식의 품목 목록과 품목군별 설정을 옮긴 자료입니다. 품목 분류는 EU 세관의 판단에 따르므로, 작성 전에 수입자와 CN 코드를 확인해 주세요." }),
  ];
}
