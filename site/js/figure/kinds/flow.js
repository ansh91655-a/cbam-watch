// 차례나 흐름: 칸마다 차례의 번호를 적고 화살표로 잇는다.
// 번호의 줄은 화살 모양의 띠로 이어지고, 이름과 설명은 그 아래에 놓인다. 넓은 화면에서는 가로로, 좁은 화면에서는 세로로 놓인다(css/figures.css).
import { h } from "../../ui/dom.js";

export function flow(figure) {
  const steps = figure.steps || [];
  return h("div", { class: "fig-flow", role: "list" }, steps.map((step, at) => h("div", { class: "fig-step", role: "listitem" }, [
    h("div", { class: "fig-card" }, [
      h("span", { class: "fig-no", "aria-hidden": "true", text: at + 1 }),
      h("div", { class: "fig-step-body" }, [
        h("strong", { text: step.title }),
        step.text ? h("span", { class: "fig-text", text: step.text }) : null,
        step.tag ? h("span", { class: "fig-tag", text: step.tag }) : null,
      ]),
    ]),
  ])));
}
