// 관계도와 공정도: 칸을 격자에 놓고 선으로 잇는다. 선에 글이 있으면 번호를 달고 아래 목록에 풀어 적는다.
// 넓은 자리에서는 선을 그리고, 좁은 자리에서는 칸을 차례로 쌓고 칸마다 '다음'을 적는다(선은 감춘다). 화면 낭독기는 어느 쪽에서나 글로 읽는다.
import { art } from "../../ui/art.js";
import { h } from "../../ui/dom.js";
import { keepCodes } from "../../ui/format.js";
import { icon } from "../../ui/icons.js";
import { s } from "../../ui/svg.js";
import { onPrint } from "../onprint.js";
import { badge, head, path, route } from "../wires.js";

// 격자의 자리. 넓은 자리에서만 쓰므로(figure-maps.css) 값만 넘긴다
const area = (at, span = [1, 1]) => `--c:${at[0] + 1};--cs:${span[0]};--r:${at[1] + 1};--rs:${span[1]}`;

function box(node, next) {
  const inside = [
    art(node.art, { className: "fig-node-art" }),
    h("span", { class: "fig-node-text" }, [
      h("strong", { text: node.title }),
      node.text ? h("span", { class: "fig-text", text: keepCodes(node.text) }) : null,
      next.length ? h("span", { class: "fig-next" }, [h("span", { class: "sr", text: "다음: " }), icon("next", 12), h("span", { text: next.join(", ") })]) : null,
    ]),
  ];
  return h("li", { class: "fig-node", style: area(node.at, node.span), "data-tone": node.tone || null, "data-node": node.id },
    h(node.href ? "a" : "div", { class: "fig-box", href: node.href || null, "data-art": node.art ? "" : null, "data-tall": node.span && node.span[1] > 1 ? "" : null }, inside));
}

const flag = (on) => (on ? "" : null);

const relations = (wires, names) => (wires.length ? h("ol", { class: "fig-rels" }, wires.map((wire) => h("li", {}, [
  h("span", { class: "fig-rel-no", "aria-hidden": "true", text: wire.number }),
  h("span", {}, [
    h("strong", { class: "fig-rel-who" }, [h("span", { text: names.get(wire.from) }), h("span", { class: "sr", text: "에서" }), icon("next", 12), h("span", { text: names.get(wire.to) })]),
    h("span", { class: "fig-text", text: wire.text }),
  ]),
]))) : null);

const legend = (keys) => (keys && keys.length ? h("ul", { class: "fig-legend" }, keys.map((key) =>
  h("li", {}, [h("span", { class: "fig-swatch", "data-tone": key.tone, "aria-hidden": "true" }), h("span", { text: key.text })]))) : null);

export function graph(figure) {
  // 선은 칸뿐 아니라 묶음(frames)에서 나가거나 묶음으로 들어갈 수도 있다
  const names = new Map([...(figure.nodes || []), ...(figure.frames || []).filter((frame) => frame.id)].map((one) => [one.id, one.title]));
  let number = 0;
  const wires = (figure.wires || []).map((wire) => ({ ...wire, number: wire.text ? (number += 1) : 0 }));
  const next = (id) => wires.filter((wire) => wire.from === id && !wire.text).map((wire) => names.get(wire.to));
  const layer = s("svg", { class: "fig-wires", "aria-hidden": "true" });
  const board = h("div", { class: "fig-graph", style: `--cols:${figure.cols}`, "data-cols": figure.cols, "data-words": flag(wires.some((wire) => wire.word)), "data-numbers": flag(number > 0), "data-around": flag(wires.some((wire) => wire.out === "r" && wire.in === "r")) }, [
    ...(figure.frames || []).map((frame) => h("div", { class: "fig-frame", "data-node": frame.id || null, style: area(frame.from, [frame.to[0] - frame.from[0] + 1, frame.to[1] - frame.from[1] + 1]) }, h("span", { text: frame.title }))),
    layer,
    h("ul", { class: "fig-nodes" }, (figure.nodes || []).map((node) => box(node, next(node.id)))),
  ]);

  function draw() {
    if (getComputedStyle(board).display !== "grid") { layer.replaceChildren(); return; }
    const base = board.getBoundingClientRect();
    if (!base.width) return;
    const rects = new Map([...board.querySelectorAll("[data-node]")].map((node) => {
      const rect = node.getBoundingClientRect();
      return [node.dataset.node, { x: rect.left - base.left, y: rect.top - base.top, w: rect.width, h: rect.height }];
    }));
    layer.setAttribute("viewBox", `0 0 ${base.width} ${base.height}`);
    layer.setAttribute("width", base.width);
    layer.setAttribute("height", base.height);
    const drawn = wires.map((wire) => ({ wire, points: route(rects.get(wire.from), rects.get(wire.to), { out: wire.out, into: wire.in, outAt: wire.outAt, intoAt: wire.inAt, lane: wire.lane, turn: wire.turn }) }));
    layer.replaceChildren(
      ...drawn.map(({ wire, points }) => s("g", { class: "fig-wire", "data-dash": wire.dash ? "" : null }, [s("path", { class: "fig-line", d: path(points) }), s("path", { class: "fig-head", d: head(points) })])),
      ...drawn.filter(({ wire }) => wire.number || wire.word).map(({ wire, points }) => {
        const [x, y] = badge(points);
        const label = wire.number ? String(wire.number) : wire.word;
        const width = wire.number ? 22 : label.length * 12 + 14;
        return s("g", { class: wire.number ? "fig-badge" : "fig-word" }, [
          s("rect", { x: x - width / 2, y: y - 11, width, height: 22, rx: 11 }),
          s("text", { x, y: y + 4.2, "text-anchor": "middle", text: label }),
        ]);
      }),
    );
  }

  new ResizeObserver(draw).observe(board);
  onPrint(board, draw);
  return h("div", { class: "fig-graph-wrap" }, [board, legend(figure.keys), relations(wires.filter((wire) => wire.number), names)]);
}
