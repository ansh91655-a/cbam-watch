// 규제 하나의 화면(#rules-<규제>): 한눈에 보기, 그림, 상세 분석, 기관별 입장, 세부 절차, 연혁, 원문, 관련 소식의 차례로 놓는다.
import * as data from "../../data.js";
import { figureSection } from "../../figure/section.js";
import { photosFor } from "../../news/photo.js";
import { band } from "../../ui/band.js";
import { newsList } from "../../ui/card.js";
import { fill, h, safeLink } from "../../ui/dom.js";
import { gloss } from "../../ui/gloss.js";
import { outMark } from "../../ui/outmark.js";
import { groupTabs } from "../../ui/tabs.js";
import { analysis } from "./analysis.js";
import { aside } from "./aside.js";
import { glancePanel } from "./glance.js";
import { history } from "./history.js";
import { positions } from "./positions.js";
import { steps } from "./steps.js";
import { tool } from "./tool.js";

const NEWS = 3;   // 펼쳐 두는 관련 소식의 수

function links(rule) {
  const rows = (rule.links || []).map((link) => {
    const node = safeLink(link.url, link.text);
    if (node) node.append(outMark(14));
    return node ? h("li", {}, node) : null;
  }).filter(Boolean);
  return rows.length ? h("section", { class: "stack", "aria-labelledby": "h-links" }, [h("h2", { id: "h-links", text: "원문과 공식 페이지" }), h("ul", { class: "rule-links" }, rows)]) : null;
}

function related(rule, items) {
  const rows = (rule.relatedItems || []).map((id) => items.find((item) => item.id === id)).filter(Boolean);
  if (!rows.length) return null;
  const photos = photosFor(data.newestFirst(items));
  const cut = rows.length > NEWS + 1 ? NEWS : rows.length;
  return h("section", { class: "stack", "aria-labelledby": "h-rel" }, [
    h("div", { class: "sec-head" }, [h("h2", { id: "h-rel", text: "관련 소식" }), h("a", { href: "#news", text: "소식 모두 보기" })]),
    newsList(rows.slice(0, cut), { photos }),
    rows.length > cut ? h("details", { class: "more-fold" }, [h("summary", { text: `관련 소식 ${rows.length - cut}건 더 보기` }), newsList(rows.slice(cut), { photos })]) : null,
  ]);
}

// drawing: 규제에 딸린 그래프(rules/figure.js), read: 이 규제를 가리킨 해설서의 절들, book: 입법 절차의 자료, picture: 머리 띠 사진의 이름
export function detail(main, rule, { group, items, drawing, acts, read, book, picture }) {
  const shown = (rule.glance || {}).figure;
  fill(main,
    band(rule.name, rule.official, groupTabs("rules"), picture),
    h("div", { class: "rule-page" }, [h("div", { class: "stack-l rule-detail", "data-reading": "" }, [  // 긴 글 화면: 머리글에 읽는 자리 표시가 보인다(ui/scrollcue.js)
      h("div", { class: "stack" }, [
        h("p", { class: "crumbs" }, [h("a", { href: "#rules", text: "규제" }), h("span", { text: "›" }), h("a", { href: `#rules-${group.code}`, text: group.name })]),
        glancePanel(rule),
      ]),
      shown && !drawing ? figureSection("h-pic", "그림으로 보기", shown) : null,
      drawing,
      h("section", { class: "stack", "aria-labelledby": "h-what" }, [
        h("h2", { id: "h-what", text: "상세 내용" }),
        h("p", { class: "rule-summary", text: rule.summary }),
        analysis(rule),  // 배경, 주요 내용, 쟁점과 정세, 실무에서 볼 점(분석 글이 있는 규제만)
      ]),
      tool(rule),        // 이 규제의 값으로 계산해 보는 도구(있는 규제만)
      positions(rule),
      steps(rule, book), // 따르는 절차의 단계마다 어디까지 왔는지(절차가 적힌 규제만)
      history(rule),
      links(rule),
      related(rule, items),
    ]), aside(rule, acts, read)]),
  );
  // 현재 상황, 요약, 분석, 연혁의 글에 나온 용어에 풀이를 단다(근거 자료의 목록과 세부 절차에는 달지 않는다: 세부 절차는 단계마다 풀이가 붙어 있다).
  // 묶음의 이름이 용어의 범위와 같은 규제(영국 CBAM)에는 그 범위의 풀이를 단다
  gloss(main, ".glance-now .rule-status, .glance-now .rule-next > span, .rule-summary, .rule-analysis .an-sec:not(.an-src) p, .tl > li > p:not(.tl-src)", { scope: rule.group });
}
