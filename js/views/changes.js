// 달라진 곳 보기: 문서(법령이나 EU 집행위원회 문서)의 앞선 판과 뒤의 판에서 달라진 문단만 골라 옛 글과 새 글을 나란히 보여 준다.
// 주소는 #changes-<문서 id>이고, 대조가 여럿이면 #changes-<문서 id>.<몇 번째>로 지난 대조를 본다(1이 가장 새 것).
// 조각(조, 부속서, 절)을 덧붙이면 그 조각의 달라진 곳으로 간다: #changes-<문서 id>.<조각>, #changes-<문서 id>.<몇 번째>.<조각>.
// 규정 원문 화면의 조각 머리에 있는 '달라진 곳' 링크가 이 주소로 보낸다.
// 달라진 낱말에는 표시를 한다: 옛 글에서 빠진 말은 지운 줄로, 새 글에 들어온 말은 밑줄로(js/laws/worddiff.js).
// 원문은 조금만 바뀌었는데 국문의 표현이 크게 다른 문단(loose)은 원문에만 표시한다: 바뀌지 않은 내용이 개정된 것처럼 보이지 않게.
// 자료는 사이트를 만들 때 받아 둔 두 판의 글을 문단마다 견줘 만든 것이다(tools/laws/revisions.py).
import * as data from "../data.js";
import { wordDiff } from "../laws/worddiff.js";
import { rename } from "../router.js";
import { band } from "../ui/band.js";
import { empty, fill, h, safeLink } from "../ui/dom.js";
import { count } from "../ui/format.js";
import { outMark } from "../ui/outmark.js";
import { groupTabs } from "../ui/tabs.js";
import { unloaded } from "../ui/unloaded.js";

const OPS = [["", "전체"], ["changed", "변경"], ["added", "추가"], ["removed", "삭제"]];
const OP_NAME = { changed: "변경", added: "추가", removed: "삭제" };
const MODES = [["both", "원문·국문"], ["en", "원문"], ["ko", "국문"]];
const FOLDED = { front: "제목과 근거", recitals: "전문", closing: "맺음말", notes: "각주", cover: "표지와 일러두기" };
const isAct = (body) => (body.group || "act") === "act";
const FLASH_MS = 1800;   // 주소가 가리킨 조각을 표시해 두는 시간

// 달라진 낱말에 표시를 한 글. tag는 옛 글이면 del, 새 글이면 ins다.
function marked(pieces, tag) {
  return pieces.map(([text, changed]) => (changed ? h(tag, { text }) : text));
}

// 글 하나(원문이나 국문)의 문단. 견줄 짝이 있으면 달라진 낱말에 표시를 한다.
function text(mine, other, side, lang) {
  if (!mine) return null;
  const pieces = other ? wordDiff(side === "old" ? mine : other, side === "old" ? other : mine)[side] : [[mine, false]];
  return h("p", { class: lang === "en" ? "chg-en" : "chg-ko", lang: lang === "en" ? "en" : null }, marked(pieces, side === "old" ? "del" : "ins"));
}

// 한쪽 칸: 그 판의 원문과 국문. pair는 [원문, 국문], other는 견줄 쪽의 것(없으면 null)
function cell(side, label, pair, other, row) {
  const name = h("span", { class: "chg-side", text: label });
  if (!pair) {
    return h("div", { class: "chg-cell chg-none", "data-side": side }, [name, h("p", { class: "chg-blank", text: row.op === "added" ? "이전 판에 없는 문단입니다." : "현행본에서 삭제된 문단입니다." })]);
  }
  const [en, ko] = pair;
  const untranslated = !ko;
  return h("div", { class: "chg-cell", "data-side": side, "data-wait": untranslated || ko === en ? "" : null }, [
    name,
    text(en, other ? other[0] : "", side, "en"),
    untranslated ? h("p", { class: "chg-ko chg-wait", text: side === "old" ? "이전 판의 이 문단은 번역 준비 중입니다." : "이 문단은 번역 준비 중입니다." })
      : (ko === en ? null : text(ko, !row.loose && other && other[1] && other[1] !== other[0] ? other[1] : "", side, "ko")),
  ]);
}

function rowNode(row, part, labels, actId) {
  const here = !part.gone && row.new && row.at ? h("a", { class: "chg-go", href: `#law-${actId}.${part.id}.${row.at}`, text: "현행본에서 보기" }) : null;
  return h("div", { class: "chg-row", "data-op": row.op }, [
    h("p", { class: "chg-tag" }, [h("span", { class: "chg-op", "data-op": row.op, text: OP_NAME[row.op] }), row.at === 0 ? h("span", { class: "count", text: "제목" }) : null, here]),
    h("div", { class: "chg-pair" }, [
      cell("old", labels.from, row.old || null, row.new || null, row),
      cell("new", labels.to, row.new || null, row.old || null, row),
    ]),
  ]);
}

function partName(part) {
  return part.kind in FOLDED ? FOLDED[part.kind] : [part.ko, part.titleKo || part.title || ""].filter(Boolean).join(" ");
}

function partNode(part, labels, actId) {
  const english = part.kind === "section" ? part.title : [part.label, part.title].filter(Boolean).join(" · ");
  const tally = ["changed", "added", "removed"].map((op) => [op, part.rows.filter((row) => row.op === op).length]).filter(([, size]) => size);
  return h("section", { class: "chg-part", id: `c-${part.id}`, "data-gone": part.gone ? "" : null }, [
    h("div", { class: "law-top" }, [
      h("h2", { class: "law-head" }, [
        h("span", { class: "law-no", text: part.ko }),
        part.titleKo ? h("span", { text: part.titleKo }) : null,
        english ? h("span", { class: "law-head-en", lang: "en", text: english }) : null,
      ]),
      h("div", { class: "law-head-tools" }, [
        h("span", { class: "count", text: tally.map(([op, size]) => `${OP_NAME[op]} ${size}`).join(", ") }),
        part.gone ? h("span", { class: "pill", "data-tone": "warn", text: "현행본에서 삭제된 부분" }) : h("a", { class: "law-page", href: `#law-${actId}.${part.id}`, text: "현행본 보기" }),
      ]),
    ]),
    ...part.rows.map((row) => rowNode(row, part, labels, actId)),
  ]);
}

// 조각의 주소: 가장 새 대조면 #changes-<문서>.<조각>, 지난 대조면 몇 번째인지를 사이에 적는다
function partHref(actId, which, partId) {
  return `#changes-${actId}${which ? `.${which + 1}` : ""}.${partId}`;
}

// 주소에 적힌 조각으로 옮겨 가고 잠깐 표시한다
function reach(partId) {
  const node = document.getElementById(`c-${partId}`);
  if (!node) return;
  node.scrollIntoView({ block: "start" });
  node.dataset.flash = "true";
  setTimeout(() => { delete node.dataset.flash; }, FLASH_MS);
}

// 차례의 링크는 새 탭으로 열어도 그 조각으로 가도록 온전한 주소로 적는다. 이 화면 안에서 누르면 다시 그리지 않고 옮겨 가고,
// 주소만 그 조각의 것으로 바꿔 둔다(규정 원문의 조, 해설서의 절과 같다: 그 주소를 남에게 줄 수 있고, 다른 화면에 갔다가 돌아오면 그 조각에서 시작한다).
function toc(revision, actId, which) {
  return h("nav", { class: "law-toc", "aria-label": "변경 사항 목차" }, h("ul", {}, revision.parts.map((part) =>
    h("li", { "data-kind": part.kind, "data-part": part.id }, h("a", { href: partHref(actId, which, part.id), onclick: (event) => {
      event.preventDefault();
      const node = document.getElementById(`c-${part.id}`);
      if (!node) return;
      node.scrollIntoView({ block: "start" });
      rename(partHref(actId, which, part.id));
    } }, [h("span", { text: partName(part) }), h("span", { class: "law-toc-en", text: `${count(part.rows.length)}건` })])))));
}

function seg(label, options, current, onPick) {
  const buttons = options.map(([key, text]) => h("button", { type: "button", text, "aria-pressed": String(key === current), onclick: () => {
    buttons.forEach((button, index) => button.setAttribute("aria-pressed", String(options[index][0] === key)));
    onPick(key);
  } }));
  return h("div", { class: "field" }, [h("span", { text: label }), h("div", { class: "seg", role: "group", "aria-label": label }, buttons)]);
}

export async function render(main, arg) {
  const [actId, ...rest] = String(arg || "").split(".");
  const nth = rest.find((one) => /^\d+$/.test(one)) || "1";       // 몇 번째 대조인지(숫자)
  const partId = rest.find((one) => !/^\d+$/.test(one)) || "";    // 가서 볼 조각(art-7, annex-iv, sec-4-3)
  const acts = await data.laws();
  const act = acts.find((one) => one.id === actId);
  const body = act && act.changes ? await data.changes(actId) : null;   // 달라진 곳이 있는 문서만 자료를 받는다(없는 파일을 청하지 않는다)
  if (!body || !body.revisions || !body.revisions.length) {
    fill(main, band("개정 비교", "", groupTabs("laws")),
      data.missed("laws/index") || (act && act.changes && !body) ? unloaded("비교 자료를") : empty(act ? "비교할 이전 판이 없습니다. 문서가 개정되면 변경 사항을 제공합니다." : "이 문서를 찾지 못했습니다."),
      h("p", {}, h("a", { href: act ? `#law-${actId}` : "#laws", text: act ? "이 문서의 원문과 번역 보기" : "규정 원문 목록으로" })));
    return "개정 비교";
  }
  document.body.dataset.wide = "";
  const which = Math.min(Math.max(Number(nth) || 1, 1), body.revisions.length) - 1;
  const revision = body.revisions[which];
  const labels = { from: revision.from.label, to: revision.to.label };
  const stats = revision.stats;
  const list = h("div", { class: "chg-body", "data-mode": "both", "data-show": "" }, revision.parts.map((part) => partNode(part, labels, actId)));
  const none = h("p", { class: "empty", hidden: true, text: "선택한 유형의 문단이 없습니다." });
  const contents = toc(revision, actId, which);
  const pick = (op) => {
    list.dataset.show = op;
    let shown = 0;
    const rows = new Map();   // 조각마다 고른 갈래의 문단 수. 차례도 이 수로 맞춘다(없는 조각은 숨긴다: 눌러도 갈 곳이 없다)
    for (const part of list.querySelectorAll(".chg-part")) {
      const mine = part.querySelectorAll(op ? `.chg-row[data-op="${op}"]` : ".chg-row").length;
      part.hidden = Boolean(op) && !mine;
      rows.set(part.id.replace(/^c-/, ""), mine);
      shown += op ? mine : 1;
    }
    for (const entry of contents.querySelectorAll("li[data-part]")) {
      const mine = rows.get(entry.dataset.part) || 0;
      entry.hidden = Boolean(op) && !mine;
      const tally = entry.querySelector(".law-toc-en");
      if (tally) tally.textContent = `${count(mine)}건`;
    }
    none.hidden = shown > 0;
  };
  const source = safeLink(revision.from.url, "이전 판 원문 보기");
  if (source) source.append(outMark(14));
  fill(main,
    band(`${body.name}: 개정 비교`, `${labels.from}과 ${labels.to}을 문단별로 비교했습니다.`, groupTabs("laws"), "laws"),
    h("div", { class: "law-bar" }, [
      h("p", { class: "crumbs" }, [h("a", { href: "#laws", text: "규정 원문" }), h("span", { text: "›" }), h("a", { href: `#law-${actId}`, text: body.name }), h("span", { text: "›" }), h("span", { text: "개정 비교" })]),
      h("div", { class: "law-tools" }, [
        seg("변경 유형", OPS, "", pick),
        seg("표시 언어", MODES, "both", (mode) => { list.dataset.mode = mode; }),
      ]),
    ]),
    body.revisions.length > 1 ? h("nav", { class: "chips", "aria-label": "비교 대상 선택" }, body.revisions.map((one, index) =>
      h("a", { class: "chip", href: `#changes-${actId}.${index + 1}`, "aria-current": index === which ? "true" : null, text: `${one.from.label} → ${one.to.label}` }))) : null,
    h("div", { class: "law-note" }, [
      h("p", { class: "chg-stats" }, [
        h("span", {}, [h("span", { class: "chg-op", "data-op": "changed", text: "변경" }), h("b", { text: count(stats.changed) })]),
        h("span", {}, [h("span", { class: "chg-op", "data-op": "added", text: "추가" }), h("b", { text: count(stats.added) })]),
        h("span", {}, [h("span", { class: "chg-op", "data-op": "removed", text: "삭제" }), h("b", { text: count(stats.removed) })]),
        h("span", { class: "count", text: `변경 없는 문단 ${count(stats.same)}개. 변경된 문단은 ${isAct(body) ? "조·부속서" : "절"} ${count(stats.parts)}개에 있습니다.` }),
      ]),
      h("p", { text: isAct(body)
        ? "조와 부속서를 문단별로 비교했습니다. 전문과 각주는 비교 대상에서 제외했으며, 각주 번호나 줄바꿈만 다른 경우는 표시하지 않습니다. 통합본은 EU 출판국이 참고용으로 제공하는 문서이며, 법적 효력은 유럽연합 관보에 게재된 원문에 있습니다."
        : "본문을 문단별로 비교했습니다. 표지와 각주 번호, 줄바꿈만 다른 경우는 표시하지 않습니다. 그림과 수식은 원문 PDF에서 확인해 주세요." }),
      h("p", { text: "이전 판에서 삭제된 문구는 취소선으로, 현행본에 추가된 문구는 밑줄로 표시합니다. 국문은 이 사이트의 비공식 번역입니다." }),
      h("p", { class: "law-note-links" }, [h("a", { href: `#law-${actId}`, text: "현행본의 원문과 번역 보기" }), source]),
    ]),
    h("div", { class: "law-layout" }, [contents, h("div", { class: "stack" }, [list, none])]),
    h("p", { class: "law-source", text: isAct(body)
      ? "원문: © European Union, EUR-Lex. 출처를 밝히고 재이용합니다. 번역: 이 사이트(용어집의 표기를 따릅니다)."
      : "원문: © European Union, EU 집행위원회 조세·관세동맹 총국. 출처를 밝히고 재이용합니다. 번역: 이 사이트(용어집의 표기를 따릅니다)." }),
  );
  if (partId) setTimeout(() => reach(partId), 0);   // 화면을 맨 위로 옮긴 뒤에 그 조각으로 간다
  return `${body.name}: 개정 비교`;
}
