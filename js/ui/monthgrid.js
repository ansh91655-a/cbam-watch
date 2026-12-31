// 한 달의 달력. 일정이 있는 날을 표시하고, 누르면 그 일정으로 옮겨 간다. 일정의 글은 옆의 목록에 있다(views/calendar/agenda.js).
import { eventHref, eventId } from "../calendar/ids.js";
import { weight } from "../calendar/upcoming.js";
import { h } from "./dom.js";
import { koreanDate } from "./format.js";

const WEEKDAYS = ["일", "월", "화", "수", "목", "금", "토"];

export { eventHref, eventId };

const two = (number) => String(number).padStart(2, "0");

// month는 1부터. events는 그해의 일정(다른 달의 것이 섞여 있어도 된다)
export function monthGrid(year, month, events, todayIso, onPick) {
  const first = new Date(Date.UTC(year, month - 1, 1)).getUTCDay();
  const length = new Date(Date.UTC(year, month, 0)).getUTCDate();
  const cells = [...WEEKDAYS.map((name) => h("span", { class: "wd", "aria-hidden": "true", text: name })), ...Array.from({ length: first }, () => h("span", { "aria-hidden": "true" }))];
  for (let dayNo = 1; dayNo <= length; dayNo += 1) {
    const iso = `${year}-${two(month)}-${two(dayNo)}`;
    const here = events.filter((event) => String(event.date) === iso).sort((a, b) => weight(b) - weight(a));
    const now = iso === todayIso ? "true" : null;
    const names = here.map((event) => event.title);
    cells.push(here.length
      ? h("button", { class: "day", type: "button", "data-kind": here[0].kind || null, "data-today": now, text: dayNo, "aria-label": `${koreanDate(iso)} ${names.join(", ")}`, title: names.join("\n"), onclick: () => onPick(here[0]) })
      : h("span", { class: "day", "data-today": now, "aria-hidden": "true", text: dayNo }));
  }
  return h("div", { class: "cal-days", role: "group", "aria-label": `${year}년 ${month}월 달력` }, cells);
}
