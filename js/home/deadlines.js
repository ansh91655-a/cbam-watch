// 첫 화면의 '앞으로 12개월 일정'에 이름을 적을 날을 고른다. 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_deadlines.py).
// 많은 기업에 해당하는 일정(자료의 scope가 main)과 다음 가격 게시를 먼저, EU 기관이 하는 일이나 일부 대상만의 일정(narrow)을 나중에 고른다.
import { aheadByDay } from "../calendar/upcoming.js";

const DEADLINE = "기한";
const PRICE = "가격";
const NAMES = 2;   // 하루에 큰 일정이 여럿이면 이만큼 이름을 적는다

// 일정 하나의 차례: 0 많은 기업의 일정, 1 기한, 2 그 밖, 3 분기마다 돌아오는 것, 4 일부 대상만의 일정
function rank(event) {
  if (event.scope === "main") return 0;
  if (event.scope === "narrow") return 4;
  if (event.minor) return 3;
  return event.kind === DEADLINE ? 1 : 2;
}

// 일정선에 점으로 놓을 날들. 분기마다 돌아오는 의무(minor)만 있는 날은 빼고 다른 일정이 있는 날에는 함께 센다.
// 이름은 그날의 앞선 일정으로 적는다. 큰 일정이 여럿인 날(1월 1일)은 둘까지 적고 나머지는 수(more)로 적는다.
export function daysIn(span, events, todayIso) {
  const days = aheadByDay(events, todayIso).filter((one) => span.holds(one.date) && one.events.some((event) => !event.minor || event.scope === "main"));
  const price = days.find((one) => one.events.some((event) => event.kind === PRICE));   // 다음에 게시되는 가격
  return days.map(({ date, events: all }) => {
    const list = [...all].sort((a, b) => rank(a) - rank(b));   // 차례가 같으면 본디의 차례(기한, 시행, 그 밖)를 지킨다
    const main = list.filter((event) => event.scope === "main").slice(0, NAMES);
    const tops = main.length ? main : list.slice(0, 1);
    return { date, kind: tops[0].kind, title: tops[0].title, more: list.length - tops.length, event: tops[0], tops, events: list, at: span.at(date), rank: price && price.date === date ? 0 : rank(list[0]) };
  });
}

// 이름을 적을 count일: 앞선 차례의 가까운 날부터 고른다. 놓는 차례는 날짜순이라 점과 이름을 잇는 선이 서로 엇갈리지 않는다.
export function named(days, count) {
  const first = days.map((one, index) => ({ one, index })).sort((a, b) => a.one.rank - b.one.rank || a.index - b.index).slice(0, count).map(({ one }) => one);
  return days.filter((one) => first.includes(one));
}

// 이름을 적지 않은 날 가운데 가까운 count일. 곧 다가오는 날을 놓치지 않게 따로 적는다. 달만 적힌 것은 언제인지 몰라 뺀다.
export function others(days, shown, count) {
  return days.filter((one) => !shown.includes(one) && String(one.date).length === 10).slice(0, count);
}

// 누구의 일정인지 한마디로(의무 일정의 첫 역할). 의무가 아닌 일정은 빈 목록
const WHO = { declarant: "EU 수입자", operator: "제3국 사업자", verifier: "검증기관", uk: "영국 수입자" };
export const whose = (events) => [...new Set(events.map((event) => WHO[(event.roles || [])[0]]).filter(Boolean))];
