// 원문 대장. EU 집행위원회가 올린 문서의 목록이다. PDF는 문서 이름을 누르면 화면에서 바로 보고, 그 밖의 파일은 내려받는다.
// 문서가 바뀌어 판이 둘 이상이면 바뀐 곳과 이전 판을 볼 수 있다.
// #docs-찾는 말로 오면 그 말로 걸러 보여 준다(사이트 검색의 결과가 이 주소로 보낸다).
import * as data from "../data.js";
import { figureSection } from "../figure/section.js";
import { band } from "../ui/band.js";
import { empty, fill, h, pill, safeLink } from "../ui/dom.js";
import { bytes, count } from "../ui/format.js";
import { icon } from "../ui/icons.js";
import { decode } from "../ui/sitesearch.js";
import { groupTabs } from "../ui/tabs.js";
import { canView, openViewer } from "../ui/viewer.js";

const LABEL = { added: "추가", removed: "삭제", changed: "변경" };

function diffView(result) {
  if (!result) return empty("비교 결과를 불러오지 못했습니다.");
  const stats = result.stats || {};
  return h("div", { class: "diff" }, [
    h("p", { class: "count", text: `${result.fromDate} 판과 ${result.toDate} 판 비교: 변경 ${stats.changed || 0}, 추가 ${stats.added || 0}, 삭제 ${stats.removed || 0}${result.truncated ? " (앞부분만 표시)" : ""}` }),
    ...(result.blocks || []).map((block) => h("div", { class: "diff-block", "data-op": block.op }, [
      h("span", { class: "diff-label", text: LABEL[block.op] || block.op }),
      block.old ? h("p", { class: "diff-old", text: block.old }) : null,
      block.new ? h("p", { text: block.new }) : null,
    ])),
  ]);
}

// 문서 이름 아래의 한 줄. 문서 이름이 파일 이름에서 온 것이면 파일 이름을 되풀이하지 않는다.
function meta(doc) {
  const stem = String(doc.filename).replace(/\.[^.]+$/, "").replace(/_/g, " ").replace(/\s+/g, " ").trim();
  return [stem === doc.title ? "" : doc.filename, doc.pages ? `${count(doc.pages)}쪽` : "", doc.bytes ? bytes(doc.bytes) : "", doc.date ? `${doc.date} 기준` : "", doc.stored ? "" : "EU 사이트로 연결"].filter(Boolean).join(", ");
}

function row(doc) {
  const detail = h("div", { hidden: true });
  // 사본이 있는 PDF는 누르면 화면에서 바로 본다. 그럴 수 없는 환경(휴대전화 등)에서는 같은 링크가 새 탭으로 열린다.
  const viewable = Boolean(doc.stored) && doc.format === "PDF";
  const main = safeLink(doc.download, "", viewable
    ? { class: "doc-main", title: `${doc.title} 바로 보기` }
    : { class: "doc-main", target: null, download: doc.filename, title: `${doc.filename} 내려받기` });
  if (main) {
    fill(main,
      h("span", { class: "doc-type", "data-type": doc.format || null, text: doc.format || "파일" }),
      h("span", { class: "doc-title", text: doc.title }),
      doc.ko ? h("span", { class: "doc-ko", text: doc.ko }) : null,   // 번역해 실은 문서의 국문 이름
      h("span", { class: "doc-meta", text: meta(doc) }),
      h("span", { class: "doc-get" }, viewable ? [icon("file", 16), h("span", { text: "바로 보기" })] : [icon("download", 16), h("span", { text: "내려받기" })]),
    );
    if (viewable) {
      main.addEventListener("click", (event) => {
        if (!canView() || event.metaKey || event.ctrlKey || event.shiftKey) return; // 새 탭으로 열려는 누름은 그대로 둔다
        event.preventDefault();
        openViewer({ title: doc.title, meta: meta(doc), url: main.href, filename: doc.filename });
      });
    }
  }
  const save = viewable ? safeLink(doc.download, "", { class: "doc-save", target: null, download: doc.filename, title: `${doc.filename} 내려받기`, "aria-label": `${doc.title} 내려받기` }) : null;
  if (save) save.append(icon("download", 18));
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
    doc.law ? h("a", { href: `#law-${doc.law}`, text: "원문과 국문 번역 보기" }) : null,   // 규정 원문 화면에 번역해 실은 문서
    doc.versions > 1 ? h("span", { text: `${doc.versions}번째 판` }) : null,
    changed,
    ...(doc.earlier || []).map((version) => safeLink(version.download, `${version.date} 판 내려받기`, { target: null })),
    doc.linked === false ? pill("게시 페이지에서 링크 삭제됨", "warn") : null,
  ].filter(Boolean);
  return h("li", { class: "doc", "data-text": `${doc.title} ${doc.filename} ${doc.ko || ""}`.toLowerCase() }, [
    h("div", { class: "doc-row" }, [main || h("span", { class: "doc-main" }, h("span", { class: "doc-title", text: doc.title })), save]),
    extra.length ? h("div", { class: "doc-extra" }, extra) : null,
    detail,
  ]);
}

export async function render(main, arg) {
  const asked = decode(arg).trim();
  const [documents, pageOf, unreachable] = await Promise.all([data.documents(), data.documentPages(), data.unreachableDocuments()]);
  const head = band("문서 자료실", "EU 집행위원회가 게시한 CBAM 문서입니다. 화면에서 바로 보거나 내려받을 수 있고, 개정된 문서는 이전 판과의 변경 사항을 제공합니다. 국문 이름이 표시된 문서는 국문 번역도 볼 수 있습니다.", groupTabs("docs"), "docs");
  if (!documents.length) {
    fill(main, head, empty("문서 목록을 준비하고 있습니다."));
    return;
  }
  // 문서가 걸려 있는 EU 집행위원회 화면별로 묶는다.
  const sourceOf = new Map(Object.entries(pageOf));
  const pages = [...new Set(documents.map((doc) => doc.page || ""))].sort((a, b) => (sourceOf.get(a)?.order ?? 999) - (sourceOf.get(b)?.order ?? 999));
  const status = h("p", { class: "count", role: "status", text: `문서 ${documents.length}건` });
  const sections = pages.map((page) => {
    const source = sourceOf.get(page);
    const mine = documents.filter((doc) => (doc.page || "") === page).sort((a, b) => String(a.title).localeCompare(String(b.title), "en", { numeric: true }));
    return h("section", { class: "stack", "data-group": "true" }, [
      h("div", { class: "sec-head" }, [
        h("h2", { text: source ? source.name : "기타 문서" }),
        source ? safeLink(source.url, "EU 집행위원회 게시 페이지 열기") : null,
      ]),
      h("ul", { class: "doc-list" }, mine.map(row)),
      unreachable[page] ? h("p", { class: "count", text: `이 목록에 없는 문서 ${unreachable[page]}건은 위의 게시 페이지에서 확인할 수 있습니다.` }) : null,
    ]);
  });
  const map = figureSection("h-doc-map", "안내 자료의 구성", "overview.guides", { lead: "EU 집행위원회가 낸 가이던스와 안내서를 주제별로 나눈 것입니다. 문서를 선택하면 원문과 국문 번역으로 이동합니다." });
  const none = h("div", { hidden: true }, empty("검색 결과가 없습니다. 다른 검색어로 다시 시도해 주세요."));

  function filter(text) {
    const words = text.toLowerCase().split(/\s+/).filter(Boolean);
    let shown = 0;
    for (const section of sections) {
      let inGroup = 0;
      for (const item of section.querySelectorAll(".doc")) {
        const hit = words.every((word) => item.dataset.text.includes(word));
        item.hidden = !hit;
        if (hit) inGroup += 1;
      }
      section.hidden = inGroup === 0;
      shown += inGroup;
    }
    status.textContent = words.length ? `문서 ${documents.length}건 중 ${shown}건` : `문서 ${documents.length}건`;
    none.hidden = shown > 0;
    map.hidden = words.length > 0;
  }

  fill(main,
    head,
    h("div", { class: "filters" }, [
      h("label", { class: "field field-grow", for: "doc-q" }, [h("span", { text: "문서 검색" }), h("input", { id: "doc-q", type: "search", value: asked, placeholder: "예: guidance, default values, 5d", oninput: (event) => filter(event.target.value) })]),
      status,
    ]),
    map,
    ...sections,
    none,
  );
  if (asked) filter(asked);
}
