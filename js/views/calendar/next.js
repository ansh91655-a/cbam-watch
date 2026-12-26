// 일정 화면 맨 위의 수치 칸: 다음 일정, 다음 기한, 첫 CBAM 신고. 보고 있는 해와 관계없이 오늘부터 가장 가까운 것을 적고, 누르면 그 일정으로 간다.
// 무엇을 놓을지는 calendar/agenda.js의 upNext가 고른다.
import { upNext } from "../../calendar/agenda.js";
import { eventHref } from "../../calendar/ids.js";
import { h } from "../../ui/dom.js";
import { daysUntil, koreanDate } from "../../ui/format.js";

function cell(label, href, date, title, same = 0, hero = false) {
  const left = daysUntil(date);
  return h("a", { class: hero ? "stat stat-hero ag-stat" : "stat ag-stat", href }, [
    h("span", { class: "stat-label", text: label }),
    h("span", { class: "stat-value" }, left ? [h("span", { text: left.toLocaleString("ko-KR") }), h("small", { text: "일 남음" })] : h("span", { text: "오늘" })),
    h("span", { class: "stat-note" }, [h("time", { datetime: date, text: koreanDate(date) }), h("b", { text: `${title}${same ? ` 외 ${same}건` : ""}` })]),
  ]);
}

// goal은 첫 신고(js/roadmap/plan.js의 goalOf)
export function nextUp(entries, goal, todayIso) {
  const pick = upNext(entries, goal, todayIso);
  if (!pick) return null;
  const { next, due, later } = pick;
  return h("div", { class: "stats ag-stats" }, [
    cell("다음 일정", eventHref(next.entry), next.entry.date, next.entry.title, next.same, true),
    due ? cell(later ? "그다음 기한" : "다음 기한", eventHref(due.entry), due.entry.date, due.entry.title, due.same) : null,
    pick.goal ? cell(goal.first ? "첫 CBAM 신고" : "다음 CBAM 신고", "#roadmap", goal.duty.date, goal.duty.title) : null,
  ]);
}
