// 조각 하나(조, 부속서, 절)의 문단들을 그 꼴에 맞게 그린다: 항·호·목의 들여쓰기와 번호, 작은 제목, 표, 수식, 각주, 개정문의 새 글 상자.
// 어느 문단이 어떤 줄이 되는지는 lines.js가, 글 한 줄의 첨자와 그림은 text.js가, 표는 table.js가 맡는다.
// 문단에는 번호를 붙인다(id가 "b-<조각>-<몇 번째>"다). 주소로 문단 하나를 바로 가리키고(#law-….<조각>.<몇 번째>), 그 문단을 인용할 때 쓴다.
import { h } from "../ui/dom.js";
import { count } from "../ui/format.js";
import { headingLevel, lines } from "./lines.js";
import { table } from "./table.js";
import { drawn, picture } from "./text.js";

const WIDE_TERM = 4;                       // 이보다 긴 번호(변수의 이름)는 넓은 번호 칸에 놓는다
const DOES = { "대체": "change", "정정": "change", "개정": "change", "신설": "new", "추가": "new", "삭제": "gone" };

// 문단에 붙는 id. at은 0부터 센 차례이고, 주소와 id에는 1부터 센 번호를 쓴다.
export function rowId(partId, at) {
  return `b-${partId}-${at + 1}`;
}

// 한 조각을 그리는 동안 함께 쓰는 것: 조각, 찾은 낱말, 그림이 든 곳
class Drawing {
  constructor(part, needles, folder) {
    this.part = part;
    this.needles = needles;
    this.folder = folder;
    this.waiting = part.blocks.length > 0 && part.blocks.every(([, ko]) => !ko);   // 실린 번역이 하나도 없는 조각
  }

  // 문단 at의 그림들: alone이면 혼자 한 줄인 것, 아니면 글 안에 든 것
  pictures(at, side, alone) {
    return ((this.part.pictures || {})[at] || []).filter((row) => Boolean(row[5]) === alone).map(([en, ko, ...rest]) => [side === "en" ? en : ko, ...rest.slice(0, 3)]);
  }

  // 문단 at의 글(한 말)의 자식들. from은 앞에서 떼어 낼 글자 수
  words(at, side, from = 0) {
    const [en, ko] = this.part.blocks[at];
    const text = side === "en" ? en : ko;
    const styles = ((this.part.styles || {})[at] || {})[en === ko ? "en" : side] || [];     // 두 말이 같은 글(변수의 이름)은 꼴도 같다
    return drawn(text, { look: { styles, pictures: this.pictures(at, side, false) }, needles: this.needles, from, folder: this.folder, glossed: side === "ko" });
  }

  // 한 줄(한 말)의 자식들: 번호, 글, 뒤에 붙는 문장 부호
  line(row, side) {
    const lead = row.lead ? row.lead.length + 1 : 0;
    const terms = (row.terms || []).flatMap((at, index) => [index ? " " : null, ...this.words(at, side)]);
    const mark = terms.length || row.lead ? h("span", { class: "law-mark" }, [...terms, row.lead ? h("span", { text: row.lead }) : null]) : null;
    const tails = (row.tails || []).flatMap((at) => this.words(at, side));
    return [mark, mark ? " " : null, ...this.words(row.at, side, lead), ...tails];
  }

  // 원문과 국문의 짝. 두 말이 같은 줄(수, 기호, 이름)은 한 번만 적는다. end는 글의 끝에 덧붙일 것을 만드는 함수다(없어도 된다)
  pair(row, end = () => null) {
    const [en, ko] = this.part.blocks[row.at];
    if (en === ko) return [h("p", { class: "law-one" }, [...this.line(row, "en"), end()])];
    return [
      h("p", { class: "law-en", lang: "en" }, [...this.line(row, "en"), end()]),
      ko ? h("p", { class: "law-ko" }, [...this.line(row, "ko"), end()]) : (this.waiting ? null : h("p", { class: "law-ko law-wait" }, h("span", { class: "pill", text: "번역 준비 중" }))),
    ];
  }
}

// 뒤의 문단에 합쳐 그린 문단(따로 적힌 번호, 문장 부호)의 자리. 주소가 그 문단을 가리켜도 찾아가게 한다
const anchors = (drawing, ats) => (ats || []).map((at) => h("span", { class: "law-anchor", id: rowId(drawing.part.id, at) }));

function boxed(line) {
  if (!line.box) return {};
  return { "data-box": [line.box.first ? "first" : "", line.box.last ? "last" : ""].join(" ").trim() || "mid" };
}

function style(line) {
  const values = [line.depth ? `--in:${line.depth}` : "", line.box ? `--box:${line.box.depth}` : ""].filter(Boolean);
  return values.join(";") || null;
}

// 혼자 한 줄인 수식의 그림. 원문과 국문의 두 칸에 걸쳐 가운데에 놓는다
function equation(drawing, line, name, number) {
  const images = drawing.pictures(line.at, "en", true).map(([, ...one]) => picture(one, drawing.folder, name, "law-eq"));
  return h("div", { class: "law-equation" }, [h("div", { class: "law-eq-box" }, images), number]);
}

function numbered(drawing, line, tool) {
  const [en, ko] = drawing.part.blocks[line.at];
  const name = `${(ko || en).replace(/^\(|\)[;,.]?$/g, "")} (원문 이미지)`;
  const number = h("p", { class: "law-eq-no" }, [h("span", { class: "law-en", lang: "en" }, drawing.line({ at: line.at, tails: line.tails }, "en")), ko ? h("span", { class: "law-ko" }, drawing.words(line.at, "ko")) : null]);
  return h("div", { class: "law-row", id: rowId(drawing.part.id, line.at), "data-shape": "formula", style: style(line), ...boxed(line) },
    [equation(drawing, line, name, number), ...anchors(drawing, line.tails), tool ? tool(line) : null]);
}

// 개정 지시의 끝에 붙는 것: 하는 일(대체, 신설 …)과, 고치는 조로 가는 링크
function doing(what, link) {
  if (!what && !link) return null;
  return h("span", { class: "law-does", lang: "ko" }, [what ? h("span", { class: "pill", "data-does": DOES[what], text: what }) : null, link ? h("a", { href: link.href, text: link.text }) : null]);
}

function paragraph(drawing, line, tool, links) {
  const level = headingLevel(line.shape);
  const what = (drawing.part.does || {})[line.at];
  const link = links ? links[line.at] : null;
  const alone = drawing.pictures(line.at, "en", true).length > 0;
  const wide = line.terms.length > 0 && line.terms.map((at) => drawing.part.blocks[at][0]).join(" ").length > WIDE_TERM;
  return h("div", {
    class: "law-row", id: rowId(drawing.part.id, line.at), style: style(line), ...boxed(line),
    "data-shape": line.shape === "p" ? null : (level ? "h" : line.shape), "data-level": level || null, "data-mark": line.lead || line.terms.length ? (wide ? "wide" : "") : null, "data-top": line.top ? "" : null,
    "data-wait": drawing.part.blocks[line.at][1] ? null : "",
  }, [
    alone ? equation(drawing, line, "원문의 수식 (이미지)", null) : null,
    ...drawing.pair(line, () => doing(what, link)), ...anchors(drawing, [...line.terms, ...line.tails]), tool ? tool(line) : null,
  ]);
}

function sheet(drawing, line) {
  const node = table(drawing.part, line, (at, inner, terms) => {
    const lead = (drawing.part.leads || [])[at] || "";
    const row = { at, lead, terms, tails: [] };
    const depth = /^li(\d)$/.exec(inner);
    return h("div", { class: "law-pair", id: rowId(drawing.part.id, at), "data-shape": inner.replace(/\d$/, "") || null, "data-mark": lead || terms.length ? "" : null, style: depth ? `--in:${depth[1]}` : null,
      "data-wait": drawing.part.blocks[at][1] ? null : "" }, [...anchors(drawing, terms), ...drawing.pair(row)]);
  });
  if (line.alone) node.classList.add("law-callout");
  for (const [name, value] of Object.entries({ style: style(line), ...boxed(line) })) if (value) node.setAttribute(name, value);
  return node;
}

function labels(drawing, line) {
  const rows = [];
  for (let at = line.from; at <= line.to; at += 1) rows.push(h("div", { class: "law-row", id: rowId(drawing.part.id, at), "data-shape": "figure" }, drawing.pair({ at })));
  return h("details", { class: "law-figure", open: drawing.needles.length ? "" : null }, [
    h("summary", {}, [h("span", { text: "그림 안의 글자" }), h("span", { class: "count", text: `${count(rows.length)}개` })]), ...rows]);
}

// 조각의 문단들을 그린 것. needles는 찾은 낱말(그 낱말에 표시를 한다), tool은 줄마다 덧붙일 것을 만드는 함수(줄을 받는다. 없어도 된다),
// folder는 수식 그림이 든 곳, links는 { 문단: { href, text } }(개정 지시가 가리키는 조로 가는 링크)다
export function rows(part, needles, { tool = null, folder = "", links = null } = {}) {
  const drawing = new Drawing(part, needles, folder);
  return lines(part).map((line) => {
    if (line.type === "table") return sheet(drawing, line);
    if (line.type === "labels") return labels(drawing, line);
    if (line.type === "equation") return numbered(drawing, line, tool);
    return paragraph(drawing, line, tool, links);
  });
}
