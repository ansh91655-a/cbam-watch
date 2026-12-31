// 달마다 나오는 자료(월간 동향)를 해와 달의 자리에 놓는다. 제목의 "(37호, 2026년 11월)"에서 호수와 달을 읽는다.
// 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_toolkit_view.py).
const ISSUE = /\((\d+)호, (\d{4})년 (\d{1,2})월\)/;

// { years: [{ year, months: [{ month, number, item } 또는 null, …열두 칸] }], others: [자료] }. 해는 새것부터. 제목에서 달을 읽지 못한 자료는 others에 남는다.
export function byMonth(items) {
  const years = new Map();
  const others = [];
  for (const item of items) {
    const found = String(item.name || item.title || "").match(ISSUE);
    const month = found ? Number(found[3]) : 0;
    if (!found || month < 1 || month > 12) {
      others.push(item);
      continue;
    }
    const year = Number(found[2]);
    if (!years.has(year)) years.set(year, Array(12).fill(null));
    years.get(year)[month - 1] = { month, number: Number(found[1]), item };
  }
  return { years: [...years.keys()].sort((a, b) => b - a).map((year) => ({ year, months: years.get(year) })), others };
}

// 설명회와 교육을 열두 달에 나눈다. 날짜는 여는 날(until), 적혀 있지 않으면 안내가 게시된 날이다.
export function byHeld(items, year) {
  const months = Array.from({ length: 12 }, () => []);
  for (const item of items) {
    const date = String(item.until || item.published || "");
    if (date.slice(0, 4) === String(year)) months[Number(date.slice(5, 7)) - 1].push(item);
  }
  return months.map((rows) => rows.reverse());
}
