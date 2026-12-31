// 입법 절차 화면의 '진행 중인 규제의 현재 단계'. 절차가 끝나지 않은 규제마다 따르는 절차와 지나온 단계, 지금 서 있는 단계, 다음 일정을 표 한 줄에 놓는다.
import { current, dots, kindOf, ongoing } from "../../procedure/model.js";
import { dotTrack } from "../../procedure/parts.js";
import { toneOf } from "../../rules/stages.js";
import { h, table } from "../../ui/dom.js";
import { countdown, koreanDate } from "../../ui/format.js";
import { stackable } from "../../ui/stack.js";
import { ruleName } from "../rules/parts.js";

function row(book, rule) {
  const kind = kindOf(book, rule.progress.kind);
  if (!kind) return null;
  const where = current(kind, rule);
  const label = `주요 단계 ${rule.progress.total}개 중 ${rule.progress.passed}개 완료`;
  return h("tr", { "data-tone": toneOf(rule) }, [
    h("th", { scope: "row" }, h("a", { href: `#rules-${rule.id}` }, ruleName(rule))),
    h("td", { class: "board-way" }, [
      h("a", { class: "board-kind", href: `#procedure-${kind.key}`, text: kind.name }),
      h("div", { class: "board-track" }, [
        dotTrack(dots(kind, rule), label),
        h("span", { class: "board-count", text: `${rule.progress.passed}/${rule.progress.total}` }),
      ]),
    ]),
    h("td", { class: "board-now" }, where.names.length ? h("p", {}, [h("em", { text: where.label }), h("span", { text: where.names.join(", ") })]) : null),
    h("td", { class: "board-next" }, rule.nextDate
      ? [h("time", { datetime: rule.nextDate, text: koreanDate(rule.nextDate) }), h("p", { text: `${rule.nextTitle || rule.next} (${countdown(rule.nextDate)})` })]
      : h("p", { text: rule.next || "다음 일정이 정해지지 않았습니다." })),
  ]);
}

export function board(book, rules) {
  const rows = ongoing(rules).map((rule) => row(book, rule)).filter(Boolean);
  if (!rows.length) return null;
  const wrap = stackable(table(["규제", "절차와 진행", "현재 또는 다음 단계", "다음 일정"], rows, "진행 중인 규제의 현재 단계"));
  wrap.classList.add("board", "stack-side");
  return h("section", { class: "stack proc-sec", id: "pr-board", tabindex: "-1", "aria-labelledby": "h-pr-board" }, [
    h("div", { class: "sec-head" }, [h("h2", { id: "h-pr-board", text: "진행 중인 규제의 현재 단계" }), h("span", { class: "count", text: `${rows.length}건` })]),
    h("p", { class: "sec-lead", text: "절차가 진행 중인 규제입니다. 점은 절차의 주요 단계를, 채워진 점은 완료한 단계를 나타냅니다. 규제명을 선택하면 단계별 날짜와 근거를 확인할 수 있습니다." }),
    wrap,
  ]);
}
