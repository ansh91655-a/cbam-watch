// 견주기: 둘이나 셋을 같은 잣대로 나란히 놓은 표. 좁은 자리에서는 잣대마다 한 묶음으로 쌓는다(css/figure-maps.css).
import { art } from "../../ui/art.js";
import { h } from "../../ui/dom.js";

export function compare(figure) {
  const sides = figure.sides || [];
  return h("div", { class: "fig-compare" }, h("table", { "data-sides": sides.length }, [
    h("thead", {}, h("tr", {}, [h("td"), ...sides.map((side) => h("th", { scope: "col" }, [
      art(side.art, { className: "fig-side-art" }), h("span", { class: "fig-side-name", text: side.title }), side.text ? h("span", { class: "fig-text", text: side.text }) : null,
    ]))])),
    h("tbody", {}, (figure.rows || []).map((row) => h("tr", {}, [
      h("th", { scope: "row", text: row.name }),
      ...(row.cells || []).map((cell, at) => h("td", { "data-side": sides[at] ? sides[at].title : "" }, h("span", { text: cell }))),
    ]))),
  ]));
}
