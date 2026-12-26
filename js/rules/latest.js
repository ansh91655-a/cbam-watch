// 규제 하나를 한 줄로 알릴 때 적을 것: 앞으로의 날짜가 있으면 다음 일정, 없으면 가장 최근에 있었던 일.
// 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_latest.py).

// 다음 일정의 이름에서 앞에 붙은 규제 이름을 뺀다("○○ 개정안 유럽의회 본회의 예정일" → "유럽의회 본회의 예정일")
function shortTitle(rule) {
  const title = String(rule.nextTitle || rule.next || "");
  return title.startsWith(`${rule.name} `) ? title.slice(rule.name.length + 1) : title;
}

export const isNext = (rule, todayIso) => Boolean(rule.nextDate) && rule.nextDate >= todayIso;

// 연혁에서 가장 늦은 일. 언론 보도로만 아는 일은 공식 기록이 있으면 뒤로 미룬다.
function lastEvent(rule) {
  const rows = [...(rule.timeline || [])].sort((a, b) => String(b.date).localeCompare(String(a.date)));
  return rows.find((event) => !event.press) || rows[0] || null;
}

// { label, date, text } 또는 null
export function latest(rule, todayIso) {
  if (isNext(rule, todayIso)) return { label: "다음 일정", date: rule.nextDate, text: shortTitle(rule) };
  const event = lastEvent(rule);
  return event ? { label: "최근 변경", date: String(event.date), text: event.text } : null;
}

// 첫 화면에 놓을 차례: 다음 일정이 가까운 것부터, 그다음은 최근에 달라진 것부터
export function byInterest(rules, todayIso) {
  const next = rules.filter((rule) => isNext(rule, todayIso)).sort((a, b) => a.nextDate.localeCompare(b.nextDate));
  const others = rules.filter((rule) => !isNext(rule, todayIso));
  const when = (rule) => String((lastEvent(rule) || {}).date || "");
  return [...next, ...others.sort((a, b) => when(b).localeCompare(when(a)))];
}
