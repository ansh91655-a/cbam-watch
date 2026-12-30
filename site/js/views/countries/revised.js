// 이 품목의 적용 값이 개정 규정으로 달라진 나라: 바뀌기 전과 뒤의 값을 나란히 놓는다. 달라진 나라가 없으면 그리지 않는다.
import { tonnes } from "../../calc/numbers.js";
import { revised } from "../../countries/compare.js";
import { h, table } from "../../ui/dom.js";
import { stackable } from "../../ui/stack.js";
import { sourceLink } from "../calc/notes.js";
import { percentGap, routeName } from "./words.js";

const OTHER = "'그 밖의 나라와 영역'의 값";

export function revisedPanel(ctx) {
  const { book, eu, state } = ctx;
  const found = revised(book, state.good.defaults[state.choice] || state.good.defaults[0]);
  if (!found.length) return null;
  const year = found[0].from;
  const value = (one) => h("td", { class: "num" }, [h("b", { text: tonnes(one.total) }), h("small", { text: [one.own ? "" : OTHER, one.routes.map((key) => routeName(eu, key)).filter(Boolean).join(", ")].filter(Boolean).join(", ") })]);
  const rows = found.map((one) => h("tr", {}, [
    h("th", { scope: "row", text: one.ko }), value(one.before), value(one.after), h("td", { class: "num", text: percentGap((one.after.total / one.before.total - 1) * 100) }),
  ]));
  return h("section", { class: "panel ct-panel ct-revised", "aria-labelledby": "h-ct-revised" }, [
    h("h2", { id: "h-ct-revised", text: `${year}년에 기본값이 바뀌는 국가` }),
    h("p", { class: "sub calc-sub" }, [h("span", { text: `이 품목의 총배출 기본값(tCO2e/t)이며 마크업을 더하기 전의 값입니다. ${year}년 1월 1일 이후 수입분에 바뀐 값을 적용했습니다. 근거: ` }), sourceLink(found[0].source)]),
    stackable(table(["국가", { text: `${year - 1}년 수입분`, num: true }, { text: `${year}년 이후 수입분`, num: true }, { text: "차이", num: true }], rows, `${year}년에 기본값이 바뀌는 국가`)),
  ]);
}
