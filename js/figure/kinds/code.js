// 코드의 자리마다의 뜻: 숫자를 토막 내어 크게 놓고, 토막마다 이름과 설명을 단다.
import { h } from "../../ui/dom.js";

export function code(figure) {
  const parts = figure.parts || [];
  return h("div", { class: "fig-code" }, [
    h("p", { class: "sr", text: parts.map((part) => part.digits).join(" ") }),
    h("ol", { class: "fig-code-parts" }, parts.map((part, at) => h("li", { style: `--k:${at}` }, [
      h("b", { text: part.digits }),
      h("span", { class: "fig-code-text" }, [h("strong", { text: part.name }), part.text ? h("span", { class: "fig-text", text: part.text }) : null]),
    ]))),
  ]);
}
