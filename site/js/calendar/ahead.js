// 첫 화면 '앞으로 12개월 일정'(js/views/home/ahead.js)의 셈. 화면 요소를 다루지 않아 브라우저 없이 시험한다(tests/test_ahead.py).
const MONTHS = 12;
export const MAX_GROUPS = 12;   // 칸이 너무 많아지면 가까운 것부터 이만큼만 보이고 나머지는 달력으로 넘긴다(좁은 화면에서는 ahead.css가 여섯 칸까지만 보인다)

const day = (value) => (String(value).length === 7 ? `${value}-01` : String(value).slice(0, 10));
const utc = (iso) => Date.UTC(Number(iso.slice(0, 4)), Number(iso.slice(5, 7)) - 1, Number(iso.slice(8, 10)) || 1);

// 이번 달 1일부터 열두 달 뒤의 1일까지
export function span(now) {
  const year = Number(now.slice(0, 4));
  const month = Number(now.slice(5, 7)) - 1;
  const start = Date.UTC(year, month, 1);
  const end = Date.UTC(year, month + MONTHS, 1);
  const months = Array.from({ length: MONTHS }, (_, index) => {
    const at = new Date(Date.UTC(year, month + index, 1));
    return { year: at.getUTCFullYear(), month: at.getUTCMonth() + 1 };
  });
  return { start, end, months, at: (iso) => (utc(iso) - start) / (end - start) };
}

// 오늘부터 열두 달 안의 일정을 날짜별로 묶는다: [{ date, events }]. 지난 일정과 가격 게시는 넣지 않는다.
export function groups(events, now) {
  const { end } = span(now);
  const ahead = events.filter((event) => event.kind !== "가격" && day(event.date) >= now && utc(day(event.date)) < end);
  const byDay = new Map();
  for (const event of ahead.sort((a, b) => day(a.date).localeCompare(day(b.date)) || String(b.date).length - String(a.date).length)) {
    const key = day(event.date);
    if (!byDay.has(key)) byDay.set(key, []);
    byDay.get(key).push(event);
  }
  return [...byDay].map(([date, list]) => ({ date, events: list })).slice(0, MAX_GROUPS);
}
