// 고른 나라들의 막대. 막대의 전체 길이는 마크업을 더한 값이고, 짙은 부분이 비교하는 값(기본값이나 인증서 수)이다.
import { byValue, gap, HOME } from "../../countries/compare.js";
import { h } from "../../ui/dom.js";
import { homeOf, METRIC_NAME, percentGap, routeName, shown, topic, UNIT } from "./words.js";

const LEGEND = { value: ["총배출 기본값", "마크업"], certificates: ["제출할 인증서", "무상할당 조정"] };

function line(ctx, row, top, home) {
  const { eu, state: { metric } } = ctx;
  const part = metric === "value" ? row.total : row.certificates;
  const share = (value) => `${Math.min(100, (value / top) * 100).toFixed(2)}%`;
  const difference = row.code === HOME ? "기준" : percentGap(gap(row, home, metric));
  const under = [row.own ? "" : "'그 밖의 나라와 영역'의 값", metric === "certificates" || row.route ? routeName(eu, row.route) : ""].filter(Boolean).join(", ");
  return h("li", { class: "ct-bar", "data-home": row.code === HOME ? "" : null }, [
    h("span", { class: "ct-name" }, [h("b", { text: row.ko }), under ? h("small", { text: under }) : null]),
    h("span", { class: "ct-track", "aria-hidden": "true" }, [h("i", { class: "ct-all", style: `width:${share(row.marked)}` }), h("i", { class: "ct-part", style: `width:${share(part)}` })]),
    h("span", { class: "ct-value" }, [h("b", { text: shown(row, metric) }), h("small", { text: difference })]),
  ]);
}

export function barsPanel(ctx) {
  const { state, found, book } = ctx;
  const { metric, year } = state;
  const home = homeOf(found);
  const list = byValue(state.picked.map((code) => found.countries.find((row) => row.code === code)).filter(Boolean), metric);
  const all = found.other ? [...list, found.other] : list;
  const top = Math.max(...all.map((row) => row.marked), 0.001);
  const [dark, light] = LEGEND[metric];
  const least = metric === "certificates" ? list.find((row) => row.total < home.total && row.certificates > home.certificates) : null;
  return h("section", { class: "panel ct-panel", "aria-labelledby": "h-ct-bars" }, [
    h("h2", { id: "h-ct-bars", text: "선택한 국가 비교" }),
    h("p", { class: "sub calc-sub", text: `${METRIC_NAME[metric]}(${UNIT[metric]})${metric === "value" ? "을" : "를"} 낮은 순서로 표시합니다. 비율은 대한민국과의 차이입니다.` }),
    h("ul", { class: "ct-legend" }, [
      h("li", {}, [h("span", { class: "ct-key", "aria-hidden": "true" }), h("span", { text: dark })]),
      h("li", {}, [h("span", { class: "ct-key ct-key-light", "aria-hidden": "true" }), h("span", { text: `${light}(${year}년)` })]),
    ]),
    h("ol", { class: "ct-bars" }, all.map((row) => line(ctx, row, top, home))),
    least ? h("p", { class: "calc-even", text: `${topic(least.ko)} 기본값이 대한민국보다 낮지만 제출할 인증서는 더 많습니다. 표에 표시된 생산경로가 '${routeName(ctx.eu, least.route)}'이어서 무상할당 조정에 적용하는 벤치마크가 ${least.benchmark.toLocaleString("ko-KR")}로 낮기 때문입니다.` }) : null,
    found.other ? h("p", { class: "count", text: `'${book.other.ko}'의 값은 표에 없는 국가와, 표에 이 품목의 값이 없는 국가에 적용합니다.` }) : null,
  ]);
}
