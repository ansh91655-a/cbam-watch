// 문서의 갈래마다 보이는 것: 문서의 구성(그림)과, 접어 두는 문서 목록(원문의 이름, 분량, 원문과 PDF로 가는 링크).
// 법령의 구성은 해설서의 그림(overview.laws)이고, 나머지 그림의 자료는 laws/maps.json에 있다(tools/laws/maps.py).
import { bookFigure } from "../../figure/book.js";
import { figureNode } from "../../figure/figure.js";
import { waitLabel } from "../../laws/ready.js";
import { h, safeLink } from "../../ui/dom.js";
import { count } from "../../ui/format.js";
import { icon } from "../../ui/icons.js";
import { outMark } from "../../ui/outmark.js";
import { stateMark } from "../law/state.js";

// 문서의 갈래: 법령과, EU 집행위원회가 낸 문서 세 갈래(가이던스와 질의응답, 등록부 이용 안내서, 보고서와 안내 자료)
export const GROUPS = [
  { key: "act", id: "h-acts", name: "법령", title: "법령의 구성",
    lead: "세부 규정은 CBAM 규정의 위임에 따라 제정됩니다. 규정을 선택하면 원문과 국문 번역으로 이동합니다. 국문은 이 사이트의 비공식 번역이며, 법적 효력은 유럽연합 관보에 게재된 원문에 있습니다." },
  { key: "guide", id: "h-guides", name: "가이던스와 질의응답", title: "가이던스와 질의응답의 구성",
    lead: "EU 집행위원회가 발간한 설명 자료로 법적 구속력은 없습니다. 수식과 그림은 원문 PDF에서 확인해 주세요." },
  { key: "manual", id: "h-manuals", name: "등록부 이용 안내서", title: "등록부 이용 안내서의 구성",
    lead: "CBAM 등록부 포털의 접근 신청과 정보 입력 방법을 설명한 EU 집행위원회 문서입니다. 화면 예시는 원문 PDF에서 확인해 주세요." },
  { key: "paper", id: "h-papers", name: "보고서와 안내 자료", title: "보고서와 안내 자료의 구성",
    lead: "EU 집행위원회의 안내 자료와 이행규정 제정 과정의 의견수렴 결과 요약입니다. 전환기간 자료에는 2026년에 시작된 확정기간의 제도와 다른 내용이 있습니다." },
];
const isAct = (act) => (act.group || "act") === "act";
export const membersOf = (acts, key) => acts.filter((act) => (act.group || "act") === key);

function size(act) {
  const annexes = act.annexes ? `부속서 ${count(act.annexes)}개` : "";
  return (isAct(act) ? [`조 ${count(act.articles)}개`, annexes] : [act.sections > 1 ? `절 ${count(act.sections)}개` : "", annexes, act.pages ? `${count(act.pages)}쪽` : ""]).filter(Boolean).join(", ");
}

// 목록에는 알림의 첫 문장만 싣는다(온 글은 문서의 화면에 있다)
function firstSentence(text) {
  const end = text.indexOf(". ");
  return end < 0 ? text : text.slice(0, end + 1);
}

function row(act, pdfs) {
  const waiting = waitLabel(act.progress);
  const source = safeLink(act.url, isAct(act) ? "EUR-Lex" : "원문 PDF");
  if (source) source.append(outMark());
  return h("li", { class: "law-item" }, [
    h("div", { class: "law-item-name" }, [
      h("a", { href: `#law-${act.id}`, text: act.name }),
      h("span", { class: "law-official", lang: "en", text: `${act.official}${act.consolidated ? ` (consolidated ${act.consolidated})` : ""}` }),
      act.remark ? h("span", { class: "law-remark", text: firstSentence(act.remark) }) : null,
      act.state ? h("span", { class: "law-item-state" }, stateMark(act.state)) : null,
    ]),
    h("p", { class: "law-item-size" }, [h("span", { text: size(act) }), waiting ? h("span", { class: "pill", text: waiting }) : null]),
    h("p", { class: "law-item-links" }, [
      act.changes ? h("a", { href: `#changes-${act.id}`, text: `변경 사항 ${count(act.changes.rows)}건`, title: `${act.changes.from} 대비` }) : null,
      pdfs[act.id] ? h("a", { href: `#pdf-${act.id}`, text: "PDF 비교" }) : null,
      act.rule ? h("a", { href: `#rules-${act.rule}`, text: "진행 상황" }) : null,
      source,
    ]),
  ]);
}

// 접어 둔 목록에 무엇이 들어 있는지 이름 옆에 적는다(변경 사항은 비교할 이전 판이 있는 문서가 있을 때만)
function inside(mine) {
  const act = isAct(mine[0]);
  return [act ? "현행 여부" : "", mine.some((one) => one.changes) ? "변경 사항" : "", act ? "EUR-Lex 링크" : "원문 PDF 링크"].filter(Boolean).join(", ");
}

function list(mine, pdfs) {
  return h("details", { class: "law-list" }, [
    h("summary", {}, [icon("file", 15), h("span", { text: "문서 목록과 원문 링크" }), h("span", { class: "count", text: `${count(mine.length)}건` }), h("span", { class: "fold-about", text: inside(mine) })]),
    h("ul", {}, mine.map((act) => row(act, pdfs))),
  ]);
}

// 아직 그림에 자리를 정하지 않은 새 문서
function rest(items) {
  if (!items.length) return null;
  return h("div", { class: "law-rest" }, [h("h3", { text: "그 밖의 문서" }), figureNode({ kind: "tiles", title: "그 밖의 문서", items }, "fig-law-rest")]);
}

export function group({ key, id, title, lead }, acts, pdfs, maps) {
  const mine = membersOf(acts, key);
  if (!mine.length) return null;
  const map = maps.find((one) => one.group === key);
  return h("section", { class: "stack law-group", id: `laws-${key}`, "aria-labelledby": id }, [
    h("div", { class: "sec-head" }, [h("h2", { id, text: title }), key === "act" ? h("a", { href: "#handbook-overview.laws", text: "해설서에서 자세히 보기" }) : null]),
    h("p", { class: "sec-lead", text: lead }),
    key === "act" ? bookFigure("overview.laws", { wide: true }) : null,
    map ? h("div", { class: "book-fig", "data-wide": "" }, figureNode(map.figure, `fig-laws-${key}`)) : null,
    map ? rest(map.rest) : null,
    list(mine, pdfs),
  ]);
}
