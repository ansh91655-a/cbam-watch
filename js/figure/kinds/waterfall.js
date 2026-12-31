// 더하고 빼는 셈: 줄마다 앞의 합에서 이어지는 막대를 놓는다. 더하는 몫과 빼는 몫, 합을 색과 부호로 가른다.
import { h } from "../../ui/dom.js";

const places = (steps) => Math.max(...steps.map((step) => (String(step.value ?? step.total).split(".")[1] || "").length), 0);

export function waterfall(figure) {
  const steps = figure.steps || [];
  const unit = figure.unit || "";
  const digits = places(steps);
  const value = (number) => Math.abs(number).toLocaleString("ko-KR", { minimumFractionDigits: digits, maximumFractionDigits: digits });
  let level = 0;
  const bars = steps.map((step) => {
    const total = typeof step.total === "number";
    const [from, to] = total ? [0, step.total] : [level, level + step.value];
    level = to;
    return { step, total, low: Math.min(from, to), high: Math.max(from, to), end: to, way: total ? "total" : step.value < 0 ? "down" : "up" };
  });
  const top = Math.max(...bars.map((bar) => bar.high), 0) || 1;
  const share = (number) => `${Math.round((number / top) * 1000) / 10}%`;
  return h("ol", { class: "fig-fall" }, bars.map(({ step, total, low, high, end, way }, at) => h("li", { "data-way": way, style: `--k:${at}` }, [
    h("span", { class: "fig-fall-name" }, [h("strong", { text: step.label }), step.text ? h("span", { class: "fig-text", text: step.text }) : null]),
    h("span", { class: "fig-fall-track", "aria-hidden": "true" }, [
      h("span", { class: "fig-fall-bar", style: `left:${share(low)};width:${share(high - low)}` }),
      at < bars.length - 1 ? h("span", { class: "fig-fall-link", style: `left:${share(end)}` }) : null,
    ]),
    h("b", { class: "fig-fall-value" }, [h("span", { text: `${total ? "" : way === "down" ? "−" : at ? "+" : ""}${value(total ? step.total : step.value)}` }), h("small", { text: ` ${unit}` })]),
  ])));
}
