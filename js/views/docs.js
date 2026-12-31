// 원문 대장. EU 집행위원회가 올린 문서의 목록이다. 문서가 걸려 있는 EU 집행위원회 화면마다 표 하나를 둔다. 표의 한 줄은 docs/row.js가 만든다.
// #docs-찾는 말로 오면 그 말로 걸러 보여 준다(사이트 검색의 결과가 이 주소로 보낸다).
import * as data from "../data.js";
import { figureSection } from "../figure/section.js";
import { rename } from "../router.js";
import { band } from "../ui/band.js";
import { empty, fill, h, safeLink } from "../ui/dom.js";
import { decode } from "../ui/sitesearch.js";
import { groupTabs } from "../ui/tabs.js";
import { unloaded } from "../ui/unloaded.js";
import { docTable } from "./docs/row.js";

export async function render(main, arg) {
  const asked = decode(arg).trim();
  const [documents, pageOf, unreachable] = await Promise.all([data.documents(), data.documentPages(), data.unreachableDocuments(), data.figures()]);
  const head = band("문서 자료실", "EU 집행위원회가 게시한 CBAM 문서입니다. 화면에서 바로 보거나 내려받을 수 있고, 개정된 문서는 이전 판과의 변경 사항을 제공합니다. ‘번역 보기’가 있는 문서는 국문 번역도 볼 수 있습니다.", groupTabs("docs"), "docs");
  if (!documents.length) {
    fill(main, head, unloaded("문서 목록을"));
    return;
  }
  // 문서가 걸려 있는 EU 집행위원회 화면별로 묶는다.
  const sourceOf = new Map(Object.entries(pageOf));
  const pages = [...new Set(documents.map((doc) => doc.page || ""))].sort((a, b) => (sourceOf.get(a)?.order ?? 999) - (sourceOf.get(b)?.order ?? 999));
  const status = h("p", { class: "count", role: "status", text: `문서 ${documents.length}건` });
  const sections = pages.map((page) => {
    const source = sourceOf.get(page);
    const mine = documents.filter((doc) => (doc.page || "") === page).sort((a, b) => (a.ko || a.title).localeCompare(b.ko || b.title, "ko", { numeric: true }));
    return h("section", { class: "stack", "data-group": "true" }, [
      h("div", { class: "sec-head" }, [
        h("h2", { text: source ? source.name : "기타 문서" }),
        source ? safeLink(source.url, "EU 집행위원회 게시 페이지 열기") : null,
      ]),
      docTable(mine, source ? source.name : "기타 문서"),
      unreachable[page] ? h("p", { class: "count", text: `이 목록에 없는 문서 ${unreachable[page]}건은 위의 게시 페이지에서 확인할 수 있습니다.` }) : null,
    ]);
  });
  const map = figureSection("h-doc-map", "안내 자료의 구성", "overview.guides", { lead: "EU 집행위원회가 낸 가이던스와 안내서를 주제별로 나눈 것입니다. 문서를 선택하면 원문과 국문 번역으로 이동합니다." });
  const dates = h("p", { class: "count", text: "‘문서 날짜’는 문서의 표지나 파일 이름에 적힌 날짜이며, 현재 판의 날짜로 확인되지 않으면 비워 둡니다. ‘수집일’은 이 사이트가 그 판을 처음 확인한 날입니다." });
  const none = h("div", { hidden: true }, empty("검색 결과가 없습니다. 다른 검색어로 다시 시도해 주세요."));

  function filter(text) {
    const words = text.toLowerCase().split(/\s+/).filter(Boolean);
    let shown = 0;
    for (const section of sections) {
      let inGroup = 0;
      for (const item of section.querySelectorAll("tr[data-text]")) {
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

  const input = h("input", { id: "doc-q", type: "search", value: asked, placeholder: "예: 가이던스, 기본값, 5d", oninput: (event) => filter(event.target.value) });
  // 다른 화면으로 옮겨 가기 전에 찾던 말을 주소에 남긴다(뒤로 가기로 돌아오면 그 말로 걸러 보인다)
  for (const section of sections) section.addEventListener("click", (event) => {
    const text = input.value.trim();
    if (event.target.closest("a[href^='#']")) rename(text ? `#docs-${encodeURIComponent(text)}` : "#docs");
  });
  fill(main,
    head,
    h("div", { class: "filters" }, [
      h("label", { class: "field field-grow", for: "doc-q" }, [h("span", { text: "문서 검색" }), input]),
      status,
    ]),
    map,
    dates,
    ...sections,
    none,
  );
  if (asked) filter(asked);
}
