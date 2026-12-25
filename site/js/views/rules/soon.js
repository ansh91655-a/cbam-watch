// 규제 전체 화면의 머리에 놓는 칸: 날짜가 정해진 다음 단계 가운데 가까운 것부터 몇 건. 없으면 null.
import { h } from "../../ui/dom.js";
import { koreanDate, today } from "../../ui/format.js";
import { ruleName } from "./parts.js";

const FEW = 4;

export function soonBlock(rules) {
  const now = today();
  const rows = rules.filter((rule) => rule.nextDate && rule.nextDate >= now)
    .sort((a, b) => a.nextDate.localeCompare(b.nextDate)).slice(0, FEW);
  if (!rows.length) return null;
  return h("section", { class: "rule-brief", "aria-labelledby": "h-soon" }, [
    h("div", { class: "sec-head" }, h("h2", { id: "h-soon", text: "다가오는 규제 일정" })),
    h("ul", {}, rows.map((rule) => h("li", {}, [
      h("time", { datetime: rule.nextDate, text: koreanDate(rule.nextDate) }),
      h("a", { href: `#rules-${rule.id}` }, ruleName(rule)),
      h("span", { text: rule.next }),
    ]))),
  ]);
}
