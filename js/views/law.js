// 문서 하나(법령이나 EU 집행위원회가 낸 문서)의 원문과 국문 번역을 문단마다 나란히 보는 화면.
// #law-<문서 id>.<조각> 꼴의 주소로 조문이나 절 하나를, #law-<문서 id>.<조각>.<몇 번째> 꼴로 문단 하나를 바로 가리킬 수 있다.
// 보는 방식은 셋이다: 나란히, 원문만, 국문만. 휴대폰에서는 두 말을 나란히 둘 폭이 없으므로 국문만 보이는 것으로 시작한다.
// 실린 번역이 없는 문단은 원문만 보이고 번역 자리에 '번역 준비 중'이라고 적힌다(퍼센트는 보여 주지 않는다).
// 이 화면의 다른 부분은 law/ 아래에 나뉘어 있다: 목차(toc), 조각(section), 이어진 자료(linked), 인용 복사(copy), 쓰는 말(words).
import * as data from "../data.js";
import { rowId } from "../laws/blocks.js";
import { translation } from "../laws/ready.js";
import { recent } from "../laws/recent.js";
import { linkedTo } from "../laws/refs.js";
import { pictureOf } from "../photo/laws.js";
import { band } from "../ui/band.js";
import { empty, fill, h, safeLink } from "../ui/dom.js";
import { count } from "../ui/format.js";
import { outMark } from "../ui/outmark.js";
import { groupTabs } from "../ui/tabs.js";
import { unloaded } from "../ui/unloaded.js";
import { wireCopy } from "./law/copy.js";
import { linkedBlock } from "./law/linked.js";
import { section } from "./law/section.js";
import { fixedBy, stateLine } from "./law/state.js";
import { contents, follow } from "./law/toc.js";
import { about, note, wordsOf } from "./law/words.js";

const MODES = [["both", "원문·국문"], ["en", "원문"], ["ko", "국문"]];
const NARROW = "(max-width: 760px)";   // 두 말을 나란히 두지 못하는 폭(css/laws-text.css와 같다)
const PICK_GROUPS = [["act", "법령"], ["guide", "가이던스와 질의응답"], ["manual", "등록부 이용 안내서"], ["paper", "보고서와 안내 자료"]];
const FLASH_MS = 2600;   // 주소로 가리킨 문단을 표시해 두는 시간

// 주소가 가리킨 조각이나 문단으로 옮겨 간다. 문단이면 잠깐 표시한다.
function reach(target, at) {
  const part = document.getElementById(`p-${target}`);
  if (!part) return;
  if (part.tagName === "DETAILS") part.open = true;
  const spot = /^\d+$/.test(at) ? document.getElementById(rowId(target, Number(at) - 1)) : null;
  const row = spot ? spot.closest(".law-row, .law-pair") || spot : null;    // 앞의 번호 줄이나 뒤의 문장 부호를 가리킨 주소는 합쳐 그린 줄로 간다
  (row || part).scrollIntoView({ block: row ? "center" : "start" });
  if (!row) return;
  row.dataset.flash = "true";
  setTimeout(() => { delete row.dataset.flash; }, FLASH_MS);
}

// 개정 지시마다, 고치는 법령의 그 조로 가는 링크: { 문단: { href, text } }. 이 개정이 들어간 통합본이 아니면 '개정 전'이라고 적는다
function amended(part, acts) {
  const base = part.base ? acts.find((act) => act.id === part.base) : null;
  if (!base || !part.entries) return null;
  return Object.fromEntries(part.entries.filter((entry) => entry.part).map((entry) => [entry.at,
    { href: `#law-${base.id}.${entry.part}`, text: `${part.merged ? "통합본" : "개정 전"} ${entry.name.replace(/ \S+$/, "")}` }]));
}

function modeButtons(body, mode) {
  const buttons = MODES.map(([key, text]) => h("button", { type: "button", text, "aria-pressed": String(key === mode), onclick: () => {
    recent.mode = key;
    body.dataset.mode = key;
    buttons.forEach((button, index) => button.setAttribute("aria-pressed", String(MODES[index][0] === key)));
  } }));
  return h("div", { class: "field" }, [h("span", { text: "보기 방식" }), h("div", { class: "seg", role: "group", "aria-label": "보기 방식" }, buttons)]);
}

function picker(act, acts) {
  const select = h("select", { id: "law-pick", onchange: (event) => { location.hash = `#law-${event.target.value}`; } },
    PICK_GROUPS.map(([key, label]) => h("optgroup", { label }, acts.filter((other) => (other.group || "act") === key)
      .map((other) => h("option", { value: other.id, selected: other.id === act.id || null, text: other.name })))));
  return h("label", { class: "field", for: "law-pick" }, [h("span", { text: "문서" }), select]);
}

// lost: 있는 문서인데(또는 목록부터) 받지 못한 때. 없는 주소와 가려 말한다
function missing(main, lost) {
  fill(main, band("규정 원문", "", groupTabs("laws")), lost ? unloaded("이 문서의 원문을") : empty("이 문서의 원문을 찾지 못했습니다."), h("p", {}, h("a", { href: "#laws", text: "규정 원문 목록으로" })));
  return "규정 원문";
}

export async function render(main, arg) {
  const [actId, target = "", at = ""] = String(arg || "").split(".");
  const [act, acts, pdfs, refs] = await Promise.all([data.law(actId), data.laws(), data.pdfs(), data.refs()]);
  if (!act) return missing(main, data.missed("laws/index") || acts.some((one) => one.id === actId));
  document.body.dataset.wide = "";
  const words = wordsOf(act);
  const state = translation(act.progress);
  // 실린 번역이 없으면 원문만 본다(보는 방식을 고르는 단추도 두지 않는다)
  const mode = state === "none" ? "en" : recent.mode || (window.matchMedia(NARROW).matches ? "ko" : "both");
  // 앞선 판과 견줘 달라진 문단이 있는 조각의 머리에는 그 조각의 달라진 곳으로 가는 링크를 단다(가장 새 대조)
  const changedParts = (act.changes && act.changes.parts) || {};
  const body = h("div", { class: "law-body", "data-mode": mode }, act.parts.map((part) => section(part, {
    here: part.id === target, needles: target ? recent.needles : [], piece: words.piece, paged: pdfs[act.id] ? act.id : "", source: act.url, folder: `data/laws/pictures/${act.id}`,
    linked: linkedTo(refs, act.id, part.id), changed: changedParts[part.id] ? { href: `#changes-${act.id}.${part.id}`, rows: changedParts[part.id] } : null, links: amended(part, acts), fixed: fixedBy(act.state, part.id),
  })));
  const said = h("p", { class: "sr", role: "status", "aria-live": "polite" });  // 복사했는지를 화면 낭독기에 알린다
  wireCopy(body, act, said);
  const nav = contents(act, words.toc);
  fill(main,
    band(act.name, about(act), groupTabs("laws"), pictureOf(act.id)),
    h("div", { class: "law-bar" }, [
      h("p", { class: "crumbs" }, [h("a", { href: "#laws", text: "규정 원문" }), h("span", { text: "›" }), h("span", { text: act.name })]),
      h("div", { class: "law-tools" }, [picker(act, acts), state === "none" ? null : modeButtons(body, mode)]),
    ]),
    h("div", { class: "law-note" }, [
      act.remark ? h("p", { class: "law-remark", text: act.remark }) : null,
      stateLine(act.state, acts),
      h("p", { text: note(act, state) }),
      h("p", { class: "law-note-links" }, [
        pdfs[act.id] ? h("a", { href: `#pdf-${act.id}`, text: "PDF로 나란히 보기" }) : null,
        act.changes && act.changes.rows ? h("a", { href: `#changes-${act.id}`, text: `이전 판과 비교(변경 ${count(act.changes.rows)}건)` }) : null,
        safeLink(act.url, words.source),
        act.rule ? h("a", { href: `#rules-${act.rule}`, text: "이 규제의 진행 상황" }) : null,
        h("a", { href: "#laws", text: "전체 규정 검색" }),
      ]),
      linkedBlock(linkedTo(refs, act.id), "이 문서의 관련 자료"),
      h("p", { class: "law-cite-tip", text: `문단 오른쪽의 복사 아이콘이나 ${words.piece} 상단의 ‘인용 복사’를 선택하면 원문, 국문, 출처, 주소가 함께 복사됩니다.` }),
    ]),
    h("div", { class: "law-layout" }, [nav, body]),
    said,
    h("p", { class: "law-source", text: words.credit }),
  );
  for (const link of main.querySelectorAll(".law-note-links a[target]")) link.append(outMark(14));
  setTimeout(() => { if (target) reach(target, at); follow(nav); }, 0);
  return act.name;
}
