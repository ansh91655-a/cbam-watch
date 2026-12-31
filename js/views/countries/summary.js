// 결과의 맨 위: 대한민국의 값, 값이 있는 나라들 가운데의 자리, 가장 낮은 나라와 가장 높은 나라
import { byValue, HOME, METRICS, placeOf } from "../../countries/compare.js";
import { h } from "../../ui/dom.js";
import { homeOf, shown, UNIT } from "./words.js";

function stat(label, value, unit, note, hero = false) {
  return h("div", { class: hero ? "stat stat-hero" : "stat" }, [
    h("span", { class: "stat-label", text: label }),
    h("span", { class: "stat-value" }, [h("span", { text: value }), unit ? h("small", { text: unit }) : null]),
    note ? h("span", { class: "stat-note", text: note }) : null,
  ]);
}

// 같은 값의 나라가 여럿이면 하나만 적고 나머지는 수로 적는다
function nameOf(list, row, metric) {
  const same = list.filter((one) => Math.abs(METRICS[metric](one) - METRICS[metric](row)) < 1e-9);
  return same.length > 1 ? `${same[0].ko} 외 ${same.length - 1}개국` : row.ko;
}

// 돌려주는 것: { node, said(화면 낭독기에 알릴 한 줄) }
export function summary(found, state) {
  const { metric, year } = state;
  const home = homeOf(found);
  const own = byValue(found.countries.filter((row) => row.own), metric);
  const place = placeOf(found.countries, HOME, metric);
  const unit = UNIT[metric];
  const [low, high] = [own[0], own[own.length - 1]];
  const note = metric === "value"
    ? (home.own ? `${year}년 마크업 ${home.markup}%를 더하면 ${home.marked.toLocaleString("ko-KR", { minimumFractionDigits: 3, maximumFractionDigits: 3 })}` : "대한민국 표에 값이 없어 '그 밖의 나라와 영역'의 값을 적용합니다")
    : `${year}년 수입분, 기본값으로 신고할 때`;
  const node = h("div", { class: "stats calc-stats ct-stats" }, [
    stat("대한민국", shown(home, metric), unit, note, true),
    place ? stat("낮은 순서", `${place.place}번째`, `/ ${place.of}개국`, place.ties ? `이 품목의 값이 있는 국가 기준, 같은 값 ${place.ties}개국` : "이 품목의 값이 있는 국가 기준") : null,
    low ? stat("가장 낮은 국가", shown(low, metric), unit, nameOf(own, low, metric)) : null,
    high ? stat("가장 높은 국가", shown(high, metric), unit, nameOf(own, high, metric)) : null,
  ].filter(Boolean));
  return { node, said: `대한민국 ${shown(home, metric)} ${unit}${place ? `, 값이 있는 ${place.of}개국 중 낮은 순서로 ${place.place}번째` : ""}` };
}
