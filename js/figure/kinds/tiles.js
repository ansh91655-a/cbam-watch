// 칸의 묶음: 이름과 한 줄 설명. photo가 있으면 그 이름의 실제 사진을 왼쪽에 작게 놓는다(여섯 부문처럼 사진이 뜻을 돕는 곳). href가 있으면 칸 전체가 그 화면으로 가는 링크다.
import { h } from "../../ui/dom.js";
import { photo } from "../../ui/photo.js";

export function tiles(figure) {
  const items = figure.items || [];
  // 넓은 자리에서 한 줄에 셋씩 놓는다. 둘이나 넷이면 둘씩 놓는다(넷을 셋과 하나로 가르지 않는다)
  const plain = items.every((item) => item.photo && !item.text);
  return h("ul", { class: "fig-tiles", "data-many": items.length > 2 && items.length !== 4 ? "" : null, "data-plain": plain ? "" : null }, items.map((item) => {
    const inside = [
      photo(item.photo, "card", { className: "fig-tile-pic" }),
      h("span", { class: "fig-tile-text" }, [h("strong", { text: item.title }), item.text ? h("span", { class: "fig-text", text: item.text }) : null]),
    ];
    return h("li", {}, item.href ? h("a", { class: "fig-tile", href: item.href }, inside) : h("div", { class: "fig-tile" }, inside));
  }));
}
