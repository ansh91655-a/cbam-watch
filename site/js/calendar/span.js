// 일정선이 그리는 기간. 일정 화면은 달력상 한 해(yearSpan), 첫 화면은 이번 달부터 열두 달(ahead, 그리는 곳은 views/home/ahead.js), 첫 신고 일정은 신고 전해부터 신고하는 해까지(monthSpan)를 그린다(ui/yearline.js).
// 화면 요소를 다루지 않아 브라우저 없이 시험한다(tests/test_span.py).

// 달까지만 적힌 일정("2027-02")은 그달 1일에 둔다
export const day = (value) => (String(value).length === 7 ? `${value}-01` : String(value).slice(0, 10));
const utc = (iso) => Date.UTC(Number(iso.slice(0, 4)), Number(iso.slice(5, 7)) - 1, Number(iso.slice(8, 10)) || 1);

// year년 month월(0부터)의 1일부터 count달. at은 날짜가 기간의 어디쯤인지(0~1), holds는 기간 안의 날짜인지.
export function monthSpan(year, month, count) {
  const start = Date.UTC(year, month, 1);
  const end = Date.UTC(year, month + count, 1);
  const months = Array.from({ length: count }, (_, index) => {
    const at = new Date(Date.UTC(year, month + index, 1));
    return { year: at.getUTCFullYear(), month: at.getUTCMonth() + 1 };
  });
  const last = new Date(end - 86400000).toISOString().slice(0, 10);
  return {
    months, last,
    at: (value) => (utc(day(value)) - start) / (end - start),
    holds: (value) => { const ms = utc(day(value)); return ms >= start && ms < end; },
  };
}

export function yearSpan(year) {
  return monthSpan(Number(year), 0, 12);
}

export function ahead(now, count = 12) {
  return monthSpan(Number(now.slice(0, 4)), Number(now.slice(5, 7)) - 1, count);
}
