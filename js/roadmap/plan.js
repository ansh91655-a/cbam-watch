// 첫 신고 일정(#roadmap)의 셈: 역할의 목표가 되는 신고 기한을 찾고, 그때까지와 그 뒤의 일정을 나눈다.
// 자료는 첫 신고 일정(roadmap.json), 의무 일정(duties.json), 게시된 일정(events.json)이다. 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_roadmap.py).
import { eventHref, eventId } from "../calendar/ids.js";
import { forRole } from "../calendar/roles.js";
import { monthSpan } from "../calendar/span.js";
import { byDate, weight } from "../calendar/upcoming.js";
import { occurrence } from "../prepare/plan.js";

// 주소의 뒷부분에서 역할을 읽는다. 없거나 모르는 역할이면 start(보던 역할, prepare/role.js), 그것도 없으면 첫 역할이다.
export const roleOf = (arg, roles, start = "") => [String(arg || ""), start].map((key) => (roles || []).find((one) => one.key === key)).find(Boolean) || (roles || [])[0] || null;

// 역할을 주소로. 역할을 적지 않은 #roadmap은 보던 역할을 여는 주소다.
export const roleHref = (key) => `#roadmap-${key}`;

// 목표: 역할의 goals 가운데 오늘이나 그 뒤의 첫 신고 기한. 모두 지났으면 마지막 것, 자료가 없으면 null.
// 해마다 돌아오는 의무는 다음 해의 일정으로 넘어간다. first는 그 제도의 첫 신고인지(화면의 말이 달라진다).
export function goalOf(role, duties, todayIso) {
  const found = (role.goals || []).map((id) => occurrence(duties, id, todayIso)).filter(Boolean).sort(byDate);
  const duty = found.find((one) => String(one.date) >= todayIso) || found[found.length - 1];
  return duty ? { duty, first: duty.id === role.goals[0], past: String(duty.date) < todayIso } : null;
}

// 그림의 기간: 신고하는 해의 앞 해 1월부터 신고하는 해의 12월까지. 이번 달이 그보다 앞서면 이번 달부터.
export function windowOf(goal, todayIso) {
  const last = Number(goal.duty.date.slice(0, 4));
  const start = [`${last - 1}-01`, todayIso.slice(0, 7)].sort()[0];
  const [year, month] = start.split("-").map(Number);
  return monthSpan(year, month - 1, (last - year) * 12 + 13 - month);
}

const NOTES = { operator: ["supplier", "생산자 준비 사항"], verifier: ["verifier", "검증기관 참고 사항"], uk: ["supplier", "생산자 준비 사항"] };

function noteOf(duty, key) {
  const [field, name] = NOTES[key] || [];
  return field && duty[field] ? { name, text: duty[field] } : null;
}

const fromDuty = (duty, key, goal) => ({
  id: duty.id, date: duty.date, kind: duty.kind, title: duty.title, text: duty.text, who: duty.who, basis: duty.basis, link: duty.link, scheme: duty.schemeName || "",
  repeat: duty.repeat || "", minor: duty.repeat === "quarter", note: noteOf(duty, key), href: `#calendar-${duty.date.slice(0, 4)}.duty-${duty.id}`, goal: duty.id === goal.duty.id, duty: true,
});

// 분기 가격의 게시 예정일만 놓는다(주마다 게시되는 가격까지 놓으면 다른 일정이 묻힌다)
const priced = (event) => event.kind === "가격" && /\d분기/.test(String(event.title));
const fromPrice = (event, text) => ({
  id: eventId(event), date: String(event.date), kind: event.kind, title: event.title, text, who: "", basis: event.sourceName || "", link: event.link || "", scheme: "EU CBAM",
  repeat: "", minor: true, note: null, href: eventHref(event), goal: false, duty: false,
});

// 역할의 일정을 나눈다: past(그림의 기간 안에서 지난 것), before(오늘부터 목표까지), after(목표 뒤, 그림의 기간 끝까지)
export function rowsOf(role, duties, events, goal, span, todayIso) {
  const mine = forRole(duties, role.key).map((duty) => fromDuty(duty, role.key, goal));
  const prices = role.prices ? (events || []).filter((event) => priced(event) && String(event.date) >= todayIso).map((event) => fromPrice(event, role.prices)) : [];
  const rows = [...mine, ...prices].filter((row) => span.holds(row.date)).sort((a, b) => byDate(a, b) || Number(b.goal) - Number(a.goal) || weight(b) - weight(a));
  const until = String(goal.duty.date);
  return {
    past: rows.filter((row) => row.date < todayIso),
    before: rows.filter((row) => row.date >= todayIso && row.date <= until),
    after: rows.filter((row) => row.date >= todayIso && row.date > until),
  };
}
