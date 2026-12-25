// 규제 목록의 표: 시행 중인 규제와 종료된 규제. 단계가 끝난 것이라 진행 표시를 그리지 않고, 같은 항목을 열로 맞추어 비교하기 쉽게 한다.
import { h, table } from "../../ui/dom.js";
import { day } from "../../ui/format.js";
import { stackable } from "../../ui/stack.js";
import { documentNumber, lastDate, nextLine, ruleName } from "./parts.js";

function row(rule) {
  const last = lastDate(rule);
  return h("tr", {}, [
    h("th", { scope: "row" }, [
      h("a", { href: `#rules-${rule.id}` }, ruleName(rule)),
      h("span", { class: "meta-line" }, [h("span", { text: rule.kind }), h("span", { text: rule.stage })]),
    ]),
    h("td", { class: "rt-doc", text: documentNumber(rule) }),
    h("td", { class: "rt-now" }, [h("p", { text: rule.status }), nextLine(rule)]),
    h("td", { class: "rt-date" }, last ? h("time", { datetime: last, text: day(last) || last }) : null),
  ]);
}

// name: 표의 이름(화면 낭독기가 읽는다)
export function settledTable(rules, name) {
  const wrap = stackable(table(["규제명", "문서 번호", "현재 상황", "최근 변경"], rules.map(row), name));
  wrap.classList.add("rule-table", "stack-side");
  return wrap;
}
