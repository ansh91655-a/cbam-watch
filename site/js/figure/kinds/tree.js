// 갈래: 맨 위의 한 칸에서 몇 묶음으로 갈라지고, 묶음마다 칸이 달린다(법령의 구성처럼). 선은 CSS가 그린다(css/figure-maps.css).
import { art } from "../../ui/art.js";
import { h } from "../../ui/dom.js";

const inside = (one) => [
  h("strong", { text: one.title }),
  one.text ? h("span", { class: "fig-text", text: one.text }) : null,
  one.tag ? h("span", { class: "fig-tag", text: one.tag }) : null,
];

const leaf = (one) => h("li", {}, h(one.href ? "a" : "div", { class: "fig-leaf", href: one.href || null }, inside(one)));

export function tree(figure) {
  const root = figure.root || {};
  const branches = figure.branches || [];
  return h("div", { class: "fig-tree", style: `--branches:${branches.length}` }, [
    h(root.href ? "a" : "div", { class: "fig-root", href: root.href || null }, [art(root.art, { className: "fig-root-art" }), h("span", { class: "fig-node-text" }, inside(root))]),
    h("ul", { class: "fig-branches" }, branches.map((branch) => h("li", { class: "fig-branch" }, [
      h("p", { class: "fig-branch-head" }, [h("strong", { text: branch.title }), branch.text ? h("span", { class: "fig-text", text: branch.text }) : null]),
      h("ul", { class: "fig-leaves" }, (branch.items || []).map(leaf)),
    ]))),
  ]);
}
