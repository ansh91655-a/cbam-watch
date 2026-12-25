// 첫 화면의 '앞으로 12개월 일정'에 이름을 적을 날을 고른다. 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_deadlines.py).
import { aheadByDay } from "../calendar/upcoming.js";

const DEADLINE = "기한";

// 일정선에 점으로 놓을 날들. 분기마다 돌아오는 의무(minor)만 있는 날은 빼고 다른 일정이 있는 날에는 함께 세며, 이름은 그날의 가장 무거운 일정으로 적는다.
export function daysIn(span, events, todayIso) {
  return aheadByDay(events, todayIso).filter((one) => span.holds(one.date) && one.events.some((event) => !event.minor))
    .map(({ date, events: list }) => ({ date, kind: list[0].kind, title: list[0].title, more: list.length - 1, event: list[0], events: list, at: span.at(date) }));
}

// 이름을 적을 count일: 기한이 있는 가까운 날부터 고르고, 모자라면 다른 가까운 날로 채운다. 놓는 차례는 날짜순이라 점과 이름을 잇는 선이 서로 엇갈리지 않는다.
export function named(days, count) {
  const first = [...days.filter((one) => one.kind === DEADLINE), ...days.filter((one) => one.kind !== DEADLINE)].slice(0, count);
  return days.filter((one) => first.includes(one));
}

// 이름을 적지 않은 날 가운데 가까운 count일. 시행일이나 입법 일정처럼 기한이 아니어도 곧 다가오는 날을 놓치지 않게 따로 적는다. 달만 적힌 것은 언제인지 몰라 뺀다.
export function others(days, shown, count) {
  return days.filter((one) => !shown.includes(one) && String(one.date).length === 10).slice(0, count);
}
