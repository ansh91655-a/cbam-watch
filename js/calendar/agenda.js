// 일정 화면의 목록을 짜는 셈: 게시된 일정(events.json)에 의무의 자세한 글(duties.json)을 붙이고, 달마다 나눈다.
// 의무 일정은 모두 게시된 일정에도 들어 있다(event.duty가 그 의무의 id). 그래서 한 일정을 두 목록에 되풀이해 적지 않고 한 줄에 모은다.
// 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_agenda.py).
import { eventId } from "./ids.js";
import { forRole } from "./roles.js";
import { byDate, byDay, isAhead } from "./upcoming.js";

// 일정마다 의무의 자료를 붙인다. 의무가 아닌 일정(가격 게시, 입법 일정)의 duty는 null이다. text는 화면에 적는 설명이다.
export function entriesOf(events, duties) {
  const known = new Map((duties || []).map((duty) => [duty.id, duty]));
  return [...(events || [])].sort(byDate).map((event) => {
    const duty = known.get(event.duty) || null;
    return { ...event, id: eventId(event), duty, text: duty ? duty.text : event.note || "" };
  });
}

// 그 역할의 일정만. 역할을 주지 않으면 모두. 의무가 아닌 일정은 역할이 없으므로 '전체'에서만 보인다.
export const ofRole = (entries, key) => (key ? entries.filter((one) => one.duty && forRole([one.duty], key).length) : entries);

const monthOf = (entry) => Number(String(entry.date).slice(5, 7));

// 달마다 나눈다: [{ months: [1], entries }]. 일정이 없는 달이 이어지면 한 칸으로 묶는다: { months: [7, 8], entries: [] }.
// from, to는 보여 줄 첫 달과 마지막 달이다.
export function monthRuns(entries, from = 1, to = 12) {
  const runs = [];
  for (let month = from; month <= to; month += 1) {
    const mine = entries.filter((one) => monthOf(one) === month);
    const last = runs[runs.length - 1];
    if (!mine.length && last && !last.entries.length) last.months.push(month);
    else runs.push({ months: [month], entries: mine });
  }
  return runs;
}

// 한 해의 일정을 지난 것과 앞으로의 것으로 나눈다. 올해가 아니면 나누지 않는다(모두 지났거나 모두 앞으로의 일정이다).
export function split(entries, year, todayIso) {
  if (String(year) !== todayIso.slice(0, 4)) return { past: [], ahead: entries };
  return { past: entries.filter((one) => !isAhead(one, todayIso)), ahead: entries.filter((one) => isAhead(one, todayIso)) };
}

// 오늘부터 가장 가까운 일정(kind를 주면 그 종류만). 같은 날에 여럿이면 가장 무거운 것(calendar/upcoming.js)을 고르고, same에 나머지의 수를 적는다.
export function nearest(entries, todayIso, kind = "") {
  const [day] = byDay(entries.filter((one) => isAhead(one, todayIso) && String(one.date).length === 10 && (!kind || one.kind === kind)));
  return day ? { entry: day.events[0], same: day.events.length - 1 } : null;
}

// 맨 위의 수치 칸에 놓을 것: 가장 가까운 일정(next), 기한(due), 신고(goal, js/roadmap/plan.js의 goalOf). 한 날을 두 칸에 되풀이해 적지 않는다.
// 가장 가까운 일정이 기한이면 due는 그 뒤의 기한이고(later가 참), 신고일이 이미 적힌 날이면 goal을 비운다. 기한이 곧 신고일이면 신고의 칸만 남긴다.
export function upNext(entries, goal, todayIso) {
  const next = nearest(entries, todayIso);
  if (!next) return null;
  const first = nearest(entries, todayIso, "기한");
  const later = Boolean(first) && first.entry.date === next.entry.date;
  const due = later ? nearest(entries.filter((one) => String(one.date) > next.entry.date), todayIso, "기한") : first;
  const filing = goal && !goal.past && goal.duty.date !== next.entry.date ? goal : null;
  return { next, due: due && filing && due.entry.date === filing.duty.date ? null : due, later, goal: filing };
}

// 주소에 해가 없을 때 처음 보일 해: 가장 가까운 일정이 있는 해. 한 해의 일정이 모두 지난 12월 말에 빈 목록부터 보이지 않게 한다. 남은 일정이 없으면 올해.
export function landingYear(entries, todayIso) {
  const next = nearest(entries, todayIso);
  return Number(String(next ? next.entry.date : todayIso).slice(0, 4));
}
