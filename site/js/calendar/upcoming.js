// 일정의 셈: 아직 지나지 않은 것, 같은 날끼리 묶기, 먼저 적을 차례. 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_upcoming.py).
const dateOf = (event) => String(event.date);

// 같은 날의 일정 가운데 먼저 적을 것을 고르는 무게. 분기마다 돌아오는 의무(minor)는 한 번뿐이거나 한 해에 한 번인 것의 뒤에 적는다.
const WEIGHT = { "기한": 3, "시행": 2, "입법": 1, "행사": 1, "가격": 0 };
export const weight = (event) => (event.minor ? 0.5 : WEIGHT[event.kind] ?? 1);

export const byDate = (a, b) => dateOf(a).localeCompare(dateOf(b));

// 아직 지나지 않은 일정인지. 달까지만 적힌 일정("2027-02")은 그달이 끝날 때까지 다가오는 일정으로 본다.
export const isAhead = (event, todayIso) => dateOf(event) >= todayIso.slice(0, dateOf(event).length);

// 일정을 날짜마다 묶는다: [{ date, events }]. 한 날 안에서는 기한, 시행, 그 밖의 차례로 놓는다.
export function byDay(events) {
  const days = new Map();
  for (const event of [...(events || [])].sort(byDate)) days.set(dateOf(event), [...(days.get(dateOf(event)) || []), event]);
  return [...days].map(([date, list]) => ({ date, events: list.sort((a, b) => weight(b) - weight(a)) }));
}

// 다가오는 일정만 날짜마다 묶는다.
export const aheadByDay = (events, todayIso) => byDay((events || []).filter((one) => isAhead(one, todayIso)));

// 가까운 날부터, 일정이 모두 size줄을 넘지 않는 데까지(첫 날은 몇 건이든 싣는다). 한 날에 most건까지만 적고 나머지는 rest에 수를 적는다.
// 일정 하나를 한 줄로 셈하고, 날마다 날짜를 적는 자리로 head줄을 더 셈한다.
export function firstDays(days, size, most, head = 0) {
  const picked = [];
  let used = 0;
  for (const one of days) {
    const shown = one.events.slice(0, most);
    if (picked.length && used + head + shown.length > size) break;
    used += head + shown.length;
    picked.push({ date: one.date, events: shown, rest: one.events.length - shown.length });
  }
  return picked;
}
