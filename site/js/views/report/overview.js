// 배출량 보고서 안내의 개요: 양식과 설명서 받기, 작성 순서와 시트 구성, 전달하는 두 가지 방식, 칸의 색, 작성 전 유의 사항.
import { hrefOf } from "../../report/place.js";
import { art } from "../../ui/art.js";
import { h, safeLink } from "../../ui/dom.js";
import { bytes, koreanDate } from "../../ui/format.js";
import { icon } from "../../ui/icons.js";
import { canView, openViewer } from "../../ui/viewer.js";
import { basis, head, letter } from "./marks.js";

// 파일 하나: 사이트에 보관한 사본이 있으면 그것을 열고, 없으면 EU 집행위원회의 주소로 간다
function file(doc, stored) {
  const kind = doc.filename.split(".").pop().toUpperCase();
  const local = stored && stored.stored ? stored.download : "";
  const meta = [doc.version, `${koreanDate(doc.date).replace(/\(.\)$/, "")} 게시`, doc.pages ? `${doc.pages}쪽` : "", bytes(doc.bytes)].filter(Boolean).join(", ");
  const main = kind === "PDF"
    ? safeLink(local || doc.url, "", { class: "btn btn-main" })
    : safeLink(local || doc.url, "", { class: "btn btn-main", target: local ? null : "_blank", download: local ? doc.filename : null });
  main.append(icon(kind === "PDF" ? "file" : "download", 16), h("span", { text: kind === "PDF" ? "바로 보기" : "내려받기" }));
  if (kind === "PDF" && local) {
    main.addEventListener("click", (event) => {
      if (!canView() || event.metaKey || event.ctrlKey || event.shiftKey) return;   // 새 탭으로 열려는 누름은 그대로 둔다
      event.preventDefault();
      openViewer({ title: doc.name, meta, url: main.href, filename: doc.filename });
    });
  }
  const origin = local ? safeLink(doc.url, "", { class: "rep-origin", "aria-label": `${doc.name}: EU 집행위원회 사이트에서 받기` }) : null;
  if (origin) origin.append(h("span", { text: "EU 집행위원회 사이트에서 받기" }), icon("out", 13));
  return h("li", { class: "rep-file" }, [
    h("span", { class: "doc-type", "data-type": kind, text: kind }),
    h("div", { class: "rep-file-body" }, [
      h("h3", { text: doc.name }),
      h("p", { text: doc.about }),
      h("p", { class: "count", text: meta }),
    ]),
    h("p", { class: "rep-file-ways" }, [main, origin]),
  ]);
}

function numbers(rows) {
  return h("ul", { class: "rep-numbers", "aria-label": "양식의 규모" }, rows.map((row) => h("li", {}, [h("b", { text: row.value }), h("span", { text: row.label })])));
}

// 작성 순서: 단계마다 하는 일과 그 단계에서 여는 시트. 시트를 누르면 그 시트의 안내로 간다.
// 단계의 이름, 설명, 삽화, 시트의 글자(tag: "A · B · C")는 자료(data/report/guide.json의 order.figure)에 있다
function order(one, sheets, result) {
  const byId = new Map(sheets.map((sheet) => [sheet.id, sheet]));
  const link = (href, mark, name, code) => h("li", {}, h("a", { class: "rep-sheet", href }, [mark, h("span", { class: "rep-sheet-name" }, [h("strong", { text: name }), h("small", { lang: "en", text: code })])]));
  const seen = new Set();   // 두 번째로 나오는 시트(결과를 확인하는 I, 수지를 마무리하는 C)는 돌아가는 것이다
  const step = (row, at) => {
    const ids = String(row.tag || "").toLowerCase().split(/[^a-z]+/).filter((id) => byId.has(id));
    const back = ids.length > 0 && ids.every((id) => seen.has(id));
    ids.forEach((id) => seen.add(id));
    return h("li", { "data-back": back ? "" : null }, [
      art(row.art, { className: "rep-step-art" }),
      h("div", { class: "rep-step-body" }, [h("h3", {}, [h("span", { class: "rep-step-no", text: at + 1 }), h("span", { text: row.title })]), h("p", { text: row.text })]),
      h("ul", { class: "rep-step-sheets" }, ids.map((id) => link(hrefOf(id), letter(id), byId.get(id).title, byId.get(id).sheet))),
    ]);
  };
  return h("section", { class: "stack", "aria-labelledby": "h-rep-order" }, [
    head("h-rep-order", "작성 순서와 시트 구성"),
    h("p", { class: "sec-lead", text: one.text }),
    h("ol", { class: "rep-steps" }, [
      ...one.figure.steps.map(step),
      h("li", { "data-auto": "" }, [
        art("spot-certificate", { className: "rep-step-art" }),
        h("div", { class: "rep-step-body" }, [h("h3", {}, h("span", { text: "자동으로 만들어지는 시트" })), h("p", { text: "입력을 마치면 요약본과 탄소가격 계산용 자료가 만들어집니다." })]),
        h("ul", { class: "rep-step-sheets" }, link(hrefOf("result"), h("span", { class: "rep-letter" }, icon("file", 16)), result.title, "Summary_1~4, CP_Interface")),
      ]),
    ]),
    basis(one),
  ]);
}

function ways(one) {
  return h("section", { class: "stack", "aria-labelledby": "h-rep-ways" }, [
    head("h-rep-ways", one.title),
    h("p", { class: "sec-lead", text: one.text }),
    h("div", { class: "rep-ways" }, one.sides.map((side) => h("section", { class: "rep-way" }, [
      h("h3", { text: side.title }),
      h("ol", {}, side.steps.map((step) => h("li", {}, [h("strong", { text: step.title }), h("p", { text: step.text }), basis(step)]))),
    ]))),
  ]);
}

function colours(rows) {
  return h("section", { class: "stack", "aria-labelledby": "h-rep-colours" }, [
    head("h-rep-colours", "칸의 색"),
    h("p", { class: "sec-lead", text: "양식은 칸의 색으로 입력할 칸을 구분합니다. 시트별 안내의 칸 표시에도 같은 색을 썼습니다." }),
    h("ul", { class: "rep-colours" }, rows.map((row) => h("li", {}, [
      h("span", { class: "rep-cell", "data-tone": row.tone, "aria-hidden": "true", text: row.tone === "auto" ? "=" : (row.tone === "error" ? "오류" : (row.tone === "none" ? "0" : "")) }),
      h("div", {}, [h("strong", { text: row.name }), h("p", { text: row.text })]),
    ]))),
  ]);
}

function before(rows) {
  return h("section", { class: "stack", "aria-labelledby": "h-rep-before" }, [
    head("h-rep-before", "작성 전 유의 사항"),
    h("dl", { class: "rep-notes" }, rows.map((row) => h("div", {}, [h("dt", { text: row.title }), h("dd", {}, [h("p", { text: row.text }), basis(row)])]))),
  ]);
}

const READ = [["#handbook-roles.operators", "해설서: 제3국 사업자의 역할"], ["#prepare-operator", "사업자의 준비 목록"], ["#handbook-verification", "해설서: 검증"], ["#laws", "규정 원문"]];

export function overview(guide, sheets, result, documents) {
  const stored = new Map(documents.map((doc) => [doc.id, doc]));
  return [
    h("section", { class: "stack", "aria-labelledby": "h-rep-files" }, [
      head("h-rep-files", "공식 양식과 사용 설명서"),
      h("ul", { class: "rep-files" }, Object.values(guide.documents).map((doc) => file(doc, stored.get(doc.id)))),
      numbers(guide.numbers),
    ]),
    order(guide.order, sheets, result),
    ways(guide.routes),
    colours(guide.colours),
    before(guide.before),
    h("p", { class: "prep-links" }, READ.map(([href, text]) => h("a", { href }, [icon("next", 14), h("span", { text })]))),
  ];
}
