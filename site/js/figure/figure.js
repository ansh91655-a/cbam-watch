// 설명 그림. 글을 한눈에 보이게 한 것이고, 종류마다 그리는 모듈이 따로 있다(kinds/). 해설서의 절과 부문별 정보, 규정 원문 같은 다른 메뉴가 함께 쓴다.
// 그림에만 있는 사실은 없다: 수와 날짜는 같은 자리의 글과 표에도 있다(꼴의 설명과 검사는 tools/publish/figures).
import { h } from "../ui/dom.js";
import { keepWhole } from "../ui/format.js";
import { bars } from "./kinds/bars.js";
import { code } from "./kinds/code.js";
import { compare } from "./kinds/compare.js";
import { decide } from "./kinds/decide.js";
import { equation } from "./kinds/equation.js";
import { factor } from "./kinds/factor.js";
import { flow } from "./kinds/flow.js";
import { graph } from "./kinds/graph.js";
import { lanes } from "./kinds/lanes.js";
import { matrix } from "./kinds/matrix.js";
import { ring } from "./kinds/ring.js";
import { split } from "./kinds/split.js";
import { spread } from "./kinds/spread.js";
import { stairs } from "./kinds/stairs.js";
import { threshold } from "./kinds/threshold.js";
import { tiles } from "./kinds/tiles.js";
import { timeline } from "./kinds/timeline.js";
import { tree } from "./kinds/tree.js";
import { waterfall } from "./kinds/waterfall.js";

const DRAW = { bars, code, compare, decide, equation, factor, flow, graph, lanes, matrix, ring, split, spread, stairs, threshold, tiles, timeline, tree, waterfall };

// 그림의 칸은 좁아서 CN 코드, 규정 번호, 날짜가 줄 끝에서 갈라지기 쉽다. 종류마다 챙기지 않고 그림의 글 전체에 한 번에 적용한다
function keepTogether(node) {
  const texts = document.createTreeWalker(node, NodeFilter.SHOW_TEXT);
  while (texts.nextNode()) texts.currentNode.data = keepWhole(texts.currentNode.data);
  return node;
}

// id는 그림의 이름표를 가리키는 데 쓴다(한 화면에서 그림마다 달라야 한다)
export function figureNode(figure, id) {
  const draw = figure && DRAW[figure.kind];
  if (!draw) return null;
  return keepTogether(h("figure", { class: "fig", "data-kind": figure.kind, "aria-labelledby": `${id}-cap` }, [
    h("figcaption", { class: "fig-cap", id: `${id}-cap` }, [h("span", { class: "fig-cap-mark", text: "그림" }), h("span", { text: figure.title })]),
    draw(figure, id),
    figure.note ? h("p", { class: "fig-note", text: figure.note }) : null,
  ]));
}
