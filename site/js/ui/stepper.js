// 단계 표시. 단계 이름을 차례로 늘어놓고 지금 단계를 강조한다.
import { h } from "./dom.js";

export function stepper(path, at) {
  const label = `${path.length}단계 중 ${at + 1}단계: ${path[at]}`;
  return h("ol", { class: "stepper", "aria-label": label }, path.map((name, index) =>
    h("li", { "data-state": index < at ? "done" : index === at ? "now" : "todo", "aria-current": index === at ? "step" : null }, [
      h("span", { class: "dot", "aria-hidden": "true" }),
      h("span", { class: "name", text: name }),
    ])));
}
