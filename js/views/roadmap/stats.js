// 첫 신고 일정의 수치 칸: 신고 기한까지 남은 날, 다음 일정, 신고 전후에 남은 일정의 수
import { h } from "../../ui/dom.js";
import { countdown, daysUntil, koreanDate } from "../../ui/format.js";

function stat(label, value, unit, note, hero = false) {
  return h("div", { class: hero ? "stat stat-hero" : "stat" }, [
    h("span", { class: "stat-label", text: label }),
    h("span", { class: "stat-value" }, [h("span", { text: value }), unit ? h("small", { text: unit }) : null]),
    note ? h("span", { class: "stat-note", text: note }) : null,
  ]);
}

function hero(goal, name) {
  const { date, title } = goal.duty;
  const left = daysUntil(date);
  const note = `${koreanDate(date)} ${title}`;
  if (left < 0) return stat(name, `${-left}`, "일 지남", note, true);
  return left ? stat(`${name}까지`, left.toLocaleString("ko-KR"), "일", note, true) : stat(name, "오늘", "", note, true);
}

// rows: plan.js의 rowsOf. name: "첫 신고"나 "다음 신고"
export function stats(goal, rows, name) {
  const next = [...rows.before, ...rows.after][0];
  const same = next ? [...rows.before, ...rows.after].filter((row) => row.date === next.date).length - 1 : 0;
  const due = rows.before.filter((row) => row.kind === "기한").length;
  return h("div", { class: "stats rm-stats" }, [
    hero(goal, name),
    next ? stat("다음 일정", koreanDate(next.date, false), countdown(next.date), `${next.title}${same ? ` 외 ${same}건` : ""}`) : null,
    stat(`${name}까지의 일정`, `${rows.before.length}`, "건", `이 중 기한 ${due}건${rows.after.length ? `, ${name} 이후 일정 ${rows.after.length}건` : ""}`),
  ]);
}
