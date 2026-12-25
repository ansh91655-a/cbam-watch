// 품목 코드 조회. CN 코드를 넣으면 CBAM 규정 부속서 I에 든 품목인지와 그 근거를 보여 준다.
// 판정은 js/cn/match.js가 하고, 품목 목록은 법령 원문에서 뽑은 data/cn.json이다. 문구는 이 파일에서 정한다.
// 대상 품목이면 그 아래에 한 장 보기(views/cn/sheet.js)를 놓는다: 값, 비용의 어림, 일정, 근거 조문, 읽을 곳.
import * as data from "../data.js";
import { bookFigure } from "../figure/book.js";
import { digits, verdict } from "../cn/match.js";
import { GAS, SECTOR, spaced, STATE } from "../cn/names.js";
import { proposalRule } from "../cn/stage.js";
import { band } from "../ui/band.js";
import { empty, fill, h, pill, safeLink } from "../ui/dom.js";
import { icon } from "../ui/icons.js";
import { outMark } from "../ui/outmark.js";
import { groupTabs } from "../ui/tabs.js";
import { annex } from "./cn/annex.js";
import { expansion } from "./cn/expansion.js";
import { sheet } from "./cn/sheet.js";

const EXAMPLES = ["7208", "7318 15", "7606", "2523 29 00", "3102", "7202 21 00", "8544 49", "8708 10"];

function goods(item) {
  return h("li", {}, [h("span", { class: "cn-code", text: item.shown }), h("span", { lang: "en", text: item.text })]);
}

// 목록의 한 줄(품목)을 보여 준다. 제외 품목이 있으면 함께 적는다.
// 조회한 코드와 겹치는 제외 품목은 펼쳐 보여 주고, 겹치지 않는 것(그 줄의 다른 코드를 빼는 것)은 접어 둔다.
function entryCard(hit, proposed) {
  const entry = hit.entry;
  const facts = [
    ["부문", SECTOR[entry.sector] || entry.sector],
    ["온실가스", (entry.gases || []).map((key) => GAS[key] || key).join(", ")],
    proposed ? null : ["산정 범위", entry.directOnly ? "직접배출만(부속서 II)" : "직접배출과 간접배출"],
  ].filter(Boolean);
  const listed = hit.excluded.length ? hit.excluded : hit.partly;
  const others = listed.length ? [] : (entry.except || []);
  return h("article", { class: "cn-entry", "data-sector": entry.sector }, [
    h("div", { class: "cn-entry-name" }, [h("p", { class: "cn-code", text: entry.shown }), h("p", { class: "cn-text", lang: "en", text: entry.text })]),
    h("dl", { class: "cn-facts" }, facts.map(([name, value]) => h("div", {}, [h("dt", { text: name }), h("dd", { text: value })]))),
    listed.length ? h("div", { class: "cn-except" }, [h("p", { text: hit.excluded.length ? "이 코드가 해당하는 제외 품목" : "이 품목에서 제외되는 코드" }), h("ul", {}, listed.map(goods))]) : null,
    others.length ? h("details", { class: "cn-except cn-except-other" }, [
      h("summary", { text: `이 항목에서 제외되는 코드 ${others.length}개 보기(조회한 코드는 해당 없음)` }), h("ul", {}, others.map(goods))]) : null,
  ]);
}

// 코드 앞에 ex가 붙은 품목이 있으면 그 뜻을 품목들 아래에 한 번만 적는다
function exNote(hits) {
  return hits.some((hit) => hit.entry.ex) ? h("p", { class: "cn-note", text: "코드 앞의 ex는 이 코드의 품목 중 위 품목명에 해당하는 것만 대상이라는 의미입니다." }) : null;
}

function basis(source, lead) {
  const link = safeLink(source.url, source.name);
  if (link) link.append(outMark(14));
  return h("p", { class: "cn-basis cite-line" }, [h("span", { text: lead }), link || h("span", { text: source.name })]);
}

function result(text, book, rule) {
  const now = verdict(text, book.current);
  if (now.state === "short") {
    return h("p", { class: "cn-hint", text: digits(text) ? "코드를 4자리 이상 입력해 주세요." : "CN 코드 또는 HS 코드의 앞 4~8자리를 입력해 주세요." });
  }
  const [name, tone, about] = STATE[now.state];
  const live = ["in", "part", "mixed"].includes(now.state);
  return h("div", { class: "cn-result", "data-state": now.state }, [
    // 판정과 그 판정을 낸 품목의 줄을 한 판에 잇는다
    h("div", { class: "cn-entries" }, [
      h("div", { class: "cn-verdict" }, [
        h("p", { class: "cn-query", text: spaced(now.query) }),
        pill(name, tone),
        h("p", { class: "cn-about", text: about }),
      ]),
      ...now.rows.map((hit) => entryCard(hit, false)),
    ]),
    exNote(now.rows),
    basis(book.law, "근거: "),
    // 대상이거나 일부가 대상이면 그 품목의 한 장 보기를 놓는다: 기본값과 CBAM 벤치마크, 비용의 어림, 일정, 근거 조문, 해설서, 그 부문의 소식
    live ? sheet(now) : null,
    ...expansion(text, book, rule, now, { card: entryCard, exNote, basis, goods }),
  ]);
}

function notes() {
  return h("section", { class: "panel cn-notes", "aria-labelledby": "h-cn-notes" }, [
    h("h2", { id: "h-cn-notes", text: "유의 사항" }),
    h("ul", {}, [
      h("li", { text: "한 해 동안 수입한 대상 품목의 순중량 합계가 50톤(단일 중량 임계값)을 넘지 않는 수입자는 CBAM 의무가 면제됩니다. 전력과 수소에는 이 면제가 적용되지 않습니다(CBAM 규정 제2a조, 부속서 VII)." }),
      h("li", { text: "조회 결과는 입력한 코드를 부속서의 목록과 대조한 참고 자료입니다. 실제 품목 분류는 EU 세관의 판단에 따르므로, 신고 전에 수입자와 함께 8자리 CN 코드를 확인해 주세요." }),
      h("li", { text: "품목명은 법령 원문의 영문 표기를 그대로 사용합니다. CBAM 규정의 새 통합본이 게시되면 목록도 업데이트합니다." }),
    ]),
  ]);
}

export async function render(main, arg) {
  const [book, rules] = await Promise.all([data.cn(), data.regulations()]);
  const rule = proposalRule(rules);
  const head = band("품목 코드 조회", "CN 코드를 입력하면 CBAM 대상 여부와 법령 근거를 확인할 수 있습니다.", groupTabs("cn"), "cn");
  if (!book || !Array.isArray(book.current) || !book.current.length) {
    fill(main, head, empty("품목 목록을 준비하고 있습니다."));
    return;
  }
  const holder = h("div", { "aria-live": "polite" });
  const input = h("input", { id: "cn-q", type: "search", inputmode: "numeric", autocomplete: "off", placeholder: "예: 7208 또는 7318 15 00", value: arg ? spaced(digits(arg)) : "" });
  const hint = bookFigure("scope.goods-cn", { wide: true });   // 코드를 넣기 전에는 코드의 자리가 무엇을 뜻하는지부터 보인다
  const show = () => { hint.hidden = digits(input.value).length >= 4; fill(holder, result(input.value, book, rule)); };
  input.addEventListener("input", show);
  const form = h("form", { class: "cn-form", role: "search", onsubmit: (event) => {
    event.preventDefault();
    history.replaceState(null, "", `#cn-${digits(input.value)}`);
    show();
  } }, [
    h("label", { class: "field", for: "cn-q" }, [h("span", { text: "CN 코드(HS 코드 앞 6자리도 가능)" }), input]),
    h("button", { class: "btn btn-primary", type: "submit" }, [icon("search", 16), h("span", { text: "조회" })]),
  ]);
  const examples = h("p", { class: "cn-examples" }, [h("span", { text: "예시" }), ...EXAMPLES.map((code) => h("button", {
    type: "button", class: "pill", text: code, onclick: () => { input.value = code; history.replaceState(null, "", `#cn-${digits(code)}`); show(); },
  }))]);
  // 유의 사항은 조회 칸 바로 뒤에 둔다: 넓은 화면(wide.css)에서 둘이 나란히 놓인다
  fill(main, head, h("section", { class: "cn-box" }, [form, examples, holder]), notes(), hint, annex(book));
  show();
  return arg ? `품목 코드 조회: ${spaced(digits(arg))}` : "";
}
