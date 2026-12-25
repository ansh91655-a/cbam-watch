// 첫 화면의 '다가오는 일정'. 오늘부터의 일정만 가까운 날부터, 같은 날의 일정은 날짜 하나에 묶어 적는다(calendar/upcoming.js).
// 왼쪽 칸에 날짜와 남은 날 수, 오른쪽에 일정의 이름. 해는 바뀌는 자리에만 적는다. 이름을 누르면 일정 화면의 그 일정으로 간다. 폰에서는 앞의 며칠만 보인다(home-panels.css).
import { aheadByDay, firstDays } from "../../calendar/upcoming.js";
import { caveatMark, splitCaveat } from "../../ui/caveat.js";
import { h } from "../../ui/dom.js";
import { countdown, koreanDate, today } from "../../ui/format.js";
import { eventHref } from "../../ui/monthgrid.js";
import { panelHead } from "./panelhead.js";

const LINES = 20;  // 옆 칸(가장 중요한 소식)의 높이에 맞는 줄 수. 일정 하나가 한 줄이다
const HEAD = 1.5;    // 날마다 날짜를 적는 자리의 줄 수. 하루에 한 건씩인 때에 칸이 길어지지 않게 함께 셈한다
const A_DAY = 5;     // 한 날에 이름을 적는 일정의 수

const yearOf = (date) => String(date).slice(0, 4);

// 일정의 이름. "보도 기준", "잠정" 같은 단서는 떼어 작은 표시로 적는다.
function line(event) {
  const { name, flag } = splitCaveat(event.title);
  return h("li", {}, [h("a", { href: eventHref(event), text: name }), caveatMark(flag)]);
}

function dayRow({ date, events, rest }, index, days) {
  const dated = String(date).length === 10;
  const [name, weekday] = koreanDate(date, false).split("(");
  return h("li", {}, [
    h("p", { class: "when" }, [
      index && yearOf(days[index - 1].date) === yearOf(date) ? null : h("span", { class: "year", text: `${yearOf(date)}년` }),
      h("time", { datetime: date }, [h("b", { text: dated ? name : `${name} 중` }), weekday ? h("span", { text: `(${weekday}` }) : null]),
      dated ? h("span", { class: "left", text: countdown(date) }) : null,
    ]),
    h("div", { class: "day-body" }, [
      h("ul", { class: "what" }, events.map(line)),
      rest ? h("a", { class: "day-rest", href: `#calendar-${yearOf(date)}`, text: `이 날 일정 ${rest}건 더 보기` }) : null,
    ]),
  ]);
}

export function schedule(events) {
  const days = firstDays(aheadByDay(events, today()), LINES, A_DAY, HEAD);
  if (!days.length) return null;
  return h("section", { class: "panel b-5", "aria-labelledby": "h-events" }, [
    panelHead("h-events", "calendar", "다가오는 일정", "#calendar", "일정 모두 보기"),
    h("ul", { class: "date-list" }, days.map(dayRow)),
  ]);
}
