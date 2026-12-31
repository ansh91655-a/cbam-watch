// 판단 순서: 물음을 차례로 놓고, 옆으로 나가는 답(out)마다 결론을 단다. 나머지 답은 다음 물음으로 내려간다. 마지막 칸이 끝까지 내려온 결론이다.
import { h } from "../../ui/dom.js";

const OTHER = { 예: "아니요", 아니요: "예" };

const result = (end) => h(end.href ? "a" : "div", { class: "fig-end", href: end.href || null, "data-tone": end.tone || null }, [
  h("strong", { text: end.title }), end.text ? h("span", { class: "fig-text", text: end.text }) : null,
]);

export function decide(figure) {
  const steps = figure.steps || [];
  return h("ol", { class: "fig-decide" }, [
    ...steps.map((step, at) => h("li", { class: "fig-ask-row" }, [
      h("div", { class: "fig-ask" }, [
        h("span", { class: "fig-no", "aria-hidden": "true", text: at + 1 }),
        h("span", { class: "fig-ask-text" }, [h("strong", { text: step.ask }), step.text ? h("span", { class: "fig-text", text: step.text }) : null]),
      ]),
      h("p", { class: "fig-answer", "data-way": "side" }, h("span", { text: step.out })),
      result(step.end || {}),
      h("p", { class: "fig-answer", "data-way": "down" }, h("span", {}, [h("span", { text: OTHER[step.out] || "" }), h("span", { class: "sr", text: at < steps.length - 1 ? "이면 다음 물음으로" : "이면 아래 결론으로" })])),
    ])),
    h("li", { class: "fig-last" }, result(figure.last || {})),
  ]);
}
