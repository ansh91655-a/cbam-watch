// 해마다의 몫: CBAM 계수(data/factor.json)로, 무상할당으로 조정되는 몫이 줄고 인증서로 내는 몫이 느는 모습을 해마다 한 기둥으로 보인다.
import * as data from "../../data.js";
import { h } from "../../ui/dom.js";

const percent = (number) => `${Number(number).toLocaleString("ko-KR", { maximumFractionDigits: 1 })}%`;

export function stairs(figure) {
  const holder = h("div", { class: "fig-stairs" });
  data.factor().then((book) => {
    const found = ((book && book.paths) || []).find((path) => path.key === figure.path);
    if (!found) return;
    const years = Object.keys(found.values).sort();
    holder.append(
      h("ul", { class: "fig-legend" }, [["free", figure.free], ["pay", figure.pay]].map(([tone, text]) => h("li", {}, [h("span", { class: "fig-swatch", "data-tone": tone, "aria-hidden": "true" }), h("span", { text })]))),
      h("ol", { class: "fig-stair-cols", style: `--n:${years.length}` }, years.map((year, at) => {
        const free = found.values[year];
        const pay = Math.round((100 - free) * 10) / 10;
        return h("li", { style: `--k:${at}` }, [
          h("span", { class: "sr", text: `${year}년: ${figure.free} ${percent(free)}, ${figure.pay} ${percent(pay)}` }),
          h("span", { class: "fig-stair-top", "aria-hidden": "true", text: percent(pay) }),
          h("span", { class: "fig-stair", "aria-hidden": "true" }, [
            h("span", { class: "fig-stair-pay", style: `--v:${pay}%` }),
            h("span", { class: "fig-stair-free", "data-small": free < 25 ? "" : null, style: `--v:${free}%` }, free >= 9 ? h("b", { text: percent(free) }) : null),
          ]),
          h("span", { class: "fig-stair-year", "aria-hidden": "true", text: year }),
        ]);
      })),
    );
  }).catch(() => {});  // 그림을 그리지 못해도 같은 절의 표에 값이 있다
  return holder;
}
