// 문서의 조각 하나(조, 부속서, 절, 접어 두는 전문과 각주)를 그린다: 머리, 알림, 문단, 이어진 자료.
import { rows as blockRows } from "../../laws/blocks.js";
import { h, safeLink } from "../../ui/dom.js";
import { count, koreanDate } from "../../ui/format.js";
import { withRo } from "../../ui/josa.js";
import { outMark } from "../../ui/outmark.js";
import { partButton, rowButton } from "./copy.js";
import { linkedBlock, linkedName } from "./linked.js";
import { FOLDED } from "./words.js";

// 조각의 머리: 이름, 그리고 오른쪽의 도구(PDF의 그 쪽으로 가는 링크, 인용 복사).
// paged는 이 문서를 PDF로 나란히 볼 수 있을 때의 문서 id다. changed는 앞선 판과 견줘 이 조각에서 달라진 곳({ href, rows })이다(없으면 null)
function heading(part, { paged = "", changed = null } = {}) {
  const english = part.kind === "section" ? part.title : [part.label, part.title].filter(Boolean).join(" · ");  // 절의 번호는 국문 쪽에 이미 있다
  const name = h("h2", { class: "law-head" }, [
    h("span", { class: "law-no", text: part.ko }),
    part.titleKo ? h("span", { text: part.titleKo }) : null,
    english ? h("span", { class: "law-head-en", lang: "en", text: english }) : null,
  ]);
  const tools = [
    changed ? h("a", { class: "law-page", href: changed.href, text: `변경 ${count(changed.rows)}건`, title: "이전 판과 비교해 변경된 문단 보기" }) : null,
    paged && part.page ? h("a", { class: "law-page", href: `#pdf-${paged}.p${part.page}`, text: `PDF ${count(part.page)}쪽`, title: "이 부분을 원문과 번역 PDF로 나란히 보기" }) : null,
    part.blocks.length && part.kind !== "division" ? partButton(part) : null,
  ].filter(Boolean);
  return tools.length ? h("div", { class: "law-top" }, [name, h("div", { class: "law-head-tools" }, tools)]) : name;
}

function outside(source) {
  const link = safeLink(source, "EUR-Lex의 원문");
  if (link) link.append(outMark());
  return link || h("span", { text: "EUR-Lex의 원문" });
}

// 받아 둘 때 뒷부분을 뺀 부속서(값의 표가 아주 긴 것)의 끝에 다는 알림. 뺀 줄 수와 전체를 볼 수 있는 곳을 알린다.
function cutNote(part, source) {
  if (!part.cut) return null;
  return h("p", { class: "law-cut-note" }, [h("span", { text: `이 부속서는 앞부분만 수록했으며 이후 ${count(part.cut)}개 행은 생략했습니다. 전체 내용은 ` }), outside(source), h("span", { text: "에서 확인해 주세요." })]);
}

// 수식의 그림을 받아 두지 못한 조각의 머리에 원문에서 보라고 알린다.
function formulaNote(part, source) {
  if (!part.formulas) return null;
  return h("p", { class: "law-cut-note" }, [
    h("span", { text: `이 ${part.kind === "annex" ? "부속서" : "부분"}의 수식 ${count(part.formulas)}개는 원문에 이미지로 포함되어 있어 수식 번호(예: (Equation 4))만 표시됩니다. 수식은 ` }), outside(source), h("span", { text: "에서 확인해 주세요." })]);
}

// 고친 규정이 있는데 싣고 있는 글에는 반영되지 않은 부속서의 머리에 그 사실을 적는다. fixed는 [{ by: 고친 규정의 이름, verb: 개정이나 정정, from: 뒤늦게 적용될 때의 시작일, href }]다.
function fixedNote(fixed) {
  if (!fixed.length) return null;
  return h("div", { class: "law-fixed-note" }, fixed.map((one) => h("p", {}, [
    h("span", { text: `이 부속서는 ${withRo(one.by)} ${one.verb}되었${one.from ? `으며, ${one.verb}된 내용은 ${koreanDate(one.from)}부터 적용됩니다` : "습니다"}. 아래는 ${one.verb} 전의 내용입니다.` }),
    h("a", { href: one.href, text: `${one.verb}된 내용 보기` })])));
}

// 접어 두는 조각에는 머리가 없다. 펼친 안쪽에 조각을 통째로 인용하는 단추를 둔다(문단의 단추는 자판의 차례에 없다)
function folded(part, body, open) {
  return h("details", { class: "law-part law-fold", id: `p-${part.id}`, open: open || null }, [
    h("summary", {}, [h("span", { text: FOLDED[part.kind] }), h("span", { class: "count", text: `문단 ${count(part.blocks.length)}개` })]),
    part.blocks.length ? h("div", { class: "law-head-tools law-fold-tools" }, partButton(part)) : null, ...body]);
}

// here는 주소가 이 조각을 가리키는지, piece는 조각을 부르는 말(조문, 부분), links는 개정 지시가 가리키는 조로 가는 링크({ 문단: { href, text } }), fixed는 이 조각을 고친 규정들이다
export function section(part, { here, needles, piece, paged, source, folder, linked, changed, links, fixed }) {
  if (part.kind === "division" || !part.blocks.length) return h("div", { class: "law-division", id: `p-${part.id}` }, heading(part, { paged }));   // 장의 이름이나, 글 없이 아래의 절이나 새 부속서를 담은 조각의 이름
  const rows = blockRows(part, here ? needles : [], { tool: rowButton(part), folder, links });
  if (FOLDED[part.kind]) return folded(part, rows, here);
  const missing = part.blocks.filter(([, ko]) => !ko).length;
  const waiting = part.blocks.length > 0 && missing === part.blocks.length;
  return h("section", { class: "law-part", id: `p-${part.id}`, "data-here": here ? "" : null, "data-waiting": waiting ? "" : null }, [
    heading(part, { paged, changed }),
    fixedNote(fixed),
    waiting ? h("p", { class: "law-wait-note", text: `이 ${piece}의 국문 번역은 준비 중이며, 현재 원문만 제공합니다.` }) : null,
    missing > 0 && !waiting ? h("p", { class: "law-wait-note", text: `이 ${piece}의 일부 문단은 번역 준비 중으로, 원문만 표시됩니다.` }) : null,
    formulaNote(part, source), h("div", { class: "law-text" }, rows),
    cutNote(part, source), linkedBlock(linked, linkedName(part))]);
}
