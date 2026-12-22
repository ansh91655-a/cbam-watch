// 임계값의 앞과 뒤: 막대 하나를 임계값에서 둘로 나누고, 넘지 않을 때와 넘을 때를 양쪽에 적는다. 막대의 길이는 양에 비례하지 않는다.
import { h } from "../../ui/dom.js";

const side = (one, name) => h("div", { class: "fig-zone", "data-zone": name }, [h("strong", { text: one.title }), h("ul", {}, (one.items || []).map((text) => h("li", { text })))]);

export function threshold(figure) {
  const mark = figure.mark || {};
  return h("div", { class: "fig-limit" }, [
    h("p", { class: "fig-limit-mark" }, [h("b", { text: mark.value }), h("span", { text: mark.text })]),
    h("div", { class: "fig-limit-bar", "aria-hidden": "true" }, [h("span", { "data-zone": "below" }), h("span", { "data-zone": "above" })]),
    h("div", { class: "fig-zones" }, [side(figure.below || {}, "below"), side(figure.above || {}, "above")]),
    figure.except ? h("p", { class: "fig-except" }, [h("strong", { text: figure.except.title }), figure.except.text ? h("span", { text: figure.except.text }) : null]) : null,
  ]);
}
