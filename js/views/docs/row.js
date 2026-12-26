// 원문 대장의 표와 그 한 줄. PDF는 문서 이름을 누르면 화면에서 바로 보고, 그 밖의 파일은 내려받는다.
// 날짜는 둘로 나눠 적는다: 문서가 스스로 적은 날짜(없으면 비워 둔다)와 이 사이트가 그 판을 처음 받은 날.
// 문서가 바뀌어 판이 둘 이상이면 이름 아래에서 바뀐 곳과 이전 판을 볼 수 있다.
import * as data from "../../data.js";
import { dated } from "../../docs/dated.js";
import { empty, fill, h, pill, safeLink, table } from "../../ui/dom.js";
import { bytes, count } from "../../ui/format.js";
import { icon } from "../../ui/icons.js";
import { stackable } from "../../ui/stack.js";
import { canView, openViewer } from "../../ui/viewer.js";

const LABEL = { added: "추가", removed: "삭제", changed: "변경" };

function diffView(result) {
  if (!result) return empty("비교 결과를 불러오지 못했습니다.");
  const stats = result.stats || {};
  return h("div", { class: "diff" }, [
    h("p", { class: "count", text: `${result.fromDate} 수집본과 ${result.toDate} 수집본 비교: 변경 ${stats.changed || 0}, 추가 ${stats.added || 0}, 삭제 ${stats.removed || 0}${result.truncated ? " (앞부분만 표시)" : ""}` }),
    ...(result.blocks || []).map((block) => h("div", { class: "diff-block", "data-op": block.op }, [
      h("span", { class: "diff-label", text: LABEL[block.op] || block.op }),
      block.old ? h("p", { class: "diff-old", text: block.old }) : null,
      block.new ? h("p", { text: block.new }) : null,
    ])),
  ]);
}

// 분량. 좁은 칸에서 숫자와 단위가 다른 줄로 갈리지 않게 붙임 빈칸을 쓴다
const size = (doc) => [doc.pages ? `${count(doc.pages)}쪽` : "", doc.bytes ? bytes(doc.bytes).replace(" ", "\u00a0") : ""].filter(Boolean).join(", ");

// 이름 아래에 적는 파일 이름. 문서 이름이 파일 이름에서 온 것이면 되풀이하지 않는다.
function filename(doc) {
  const stem = String(doc.filename).replace(/\.[^.]+$/, "").replace(/_/g, " ").replace(/\s+/g, " ").trim();
  return stem === doc.title ? "" : doc.filename;
}

// 줄의 맨 앞에 굵게 보이는 이름: 국문 이름이 있으면 그것을, 없으면 문서에 붙은 영문 이름을 쓴다
const nameOf = (doc) => doc.ko || doc.title;

// 문서 이름의 링크. 사본이 있는 PDF는 화면에서 바로 본다. 그럴 수 없는 환경(휴대전화 등)에서는 같은 링크가 새 탭으로 열린다.
function nameLink(doc) {
  const viewable = Boolean(doc.stored) && doc.format === "PDF";
  const link = safeLink(doc.download, nameOf(doc), viewable
    ? { class: "doc-title", title: `${doc.title} 바로 보기` }
    : { class: "doc-title", target: null, download: doc.filename, title: `${doc.filename} 내려받기` });
  if (link && viewable) {
    link.addEventListener("click", (event) => {
      if (!canView() || event.metaKey || event.ctrlKey || event.shiftKey) return; // 새 탭으로 열려는 누름은 그대로 둔다
      event.preventDefault();
      const meta = [filename(doc), size(doc), dated(doc)].filter(Boolean).join(", ");
      openViewer({ title: nameOf(doc), meta, url: link.href, filename: doc.filename });
    });
  }
  return link || h("span", { class: "doc-title", text: nameOf(doc) });
}

// 판이 둘 이상인 문서의 딸린 줄: 몇 번째 판인지, 바뀐 곳, 이전 판
function versions(doc) {
  const detail = h("div", { hidden: true });
  const changed = doc.diff ? h("button", {
    class: "btn", type: "button", text: "변경 사항 보기", "aria-expanded": "false",
    onclick: async (event) => {
      const open = detail.hidden;
      detail.hidden = !open;
      event.target.setAttribute("aria-expanded", String(open));
      if (open && !detail.childNodes.length) {
        detail.replaceChildren(h("p", { class: "count", text: "불러오는 중" }));
        detail.replaceChildren(diffView(await data.diff(doc.diff)));
      }
    },
  }) : null;
  const extra = [
    doc.versions > 1 ? h("span", { text: `${doc.versions}번째 판` }) : null,
    changed,
    ...(doc.earlier || []).map((version) => safeLink(version.download, `${version.date} 수집본 내려받기`, { target: null })),
    doc.linked === false ? pill("게시 페이지에서 링크 삭제됨", "warn") : null,
  ].filter(Boolean);
  return extra.length ? [h("div", { class: "doc-extra ref-links" }, extra), detail] : [];
}

function row(doc) {
  const save = safeLink(doc.download, "", { class: "doc-save", target: null, download: doc.filename, title: `${doc.filename} 내려받기`, "aria-label": `${nameOf(doc)} 내려받기` });
  if (save) fill(save, icon("download", 18));
  // 국문과 영문 이름이 모두 있으면 파일 이름은 적지 않는다(내려받기 단추의 도움말과 미리 보기에는 남는다)
  const about = [doc.ko ? "" : filename(doc), doc.stored ? "" : "EU 사이트로 연결"].filter(Boolean).join(", ");
  return h("tr", { "data-text": `${doc.title} ${doc.filename} ${doc.ko || ""}`.toLowerCase() }, [
    h("td", {}, [
      nameLink(doc),
      doc.ko ? h("span", { class: "doc-en", lang: "en", text: doc.title }) : null,   // 문서에 붙은 영문 이름
      about ? h("span", { class: "doc-file", text: about }) : null,
      ...versions(doc),
    ]),
    h("td", { text: doc.format || "파일" }),
    h("td", { text: size(doc) }),
    h("td", { text: doc.issued || "" }),
    h("td", { text: doc.date || "" }),
    h("td", {}, doc.law ? h("a", { href: `#law-${doc.law}`, "aria-label": `${doc.ko || doc.title}: 원문과 국문 번역 보기`, text: "번역 보기" }) : null),   // 규정 원문 화면에 번역해 실은 문서
    h("td", {}, save),
  ]);
}

export function docTable(documents, name) {
  const list = stackable(table(["문서", "형식", "분량", "문서 날짜", "수집일", "국문 번역", "내려받기"], documents.map(row), name));
  list.classList.add("doc-table");
  return list;
}
