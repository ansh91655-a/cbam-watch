// 기업 활용 자료의 차례: 묶음마다 지금 쓸 수 있는 것과 지난 것(마감된 공고, 끝난 행사, 이전 판)을 가른다.
// 어느 묶음에 드는지(use)는 사이트를 만들 때 정해진다(tools/publish/toolkit.py). 오늘 날짜에 따라 달라지는 것만 여기에서 본다.
// 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_toolkit.py).
import { within } from "../news/recent.js";

export const TOOLKIT = "toolkit";                      // 화면의 이름이자 주소: #toolkit, #toolkit-manual
export const ICONS = { support: "support", training: "training", manual: "guide", form: "form", slides: "events", monthly: "calendar", lawko: "law" };  // 묶음의 아이콘
export const ORIGINS = ["국내", "EU", "영국"];          // 자료를 낸 곳의 차례
const FRESH = { training: 30, slides: 365 };           // 날짜가 적혀 있지 않을 때 게시한 뒤 며칠 동안 지금 것으로 보는지
const YEARLY = new Set(["support"]);                   // 해마다 새로 공고하는 묶음: 올해 것만 지금 것으로 본다
const BYGONE = "지난 공고";                            // 해가 지난 공고. 모집이 끝났는지는 확인하지 않았으므로 '마감'이라고 하지 않는다

const year = (date) => String(date || "").slice(0, 4);
const short = (date) => `${Number(date.slice(5, 7))}월 ${Number(date.slice(8, 10))}일`;

export const isTool = (item) => Boolean(item && item.use && !item.withdrawn);
// 소식 목록에는 싣지 않고 기업 활용 자료에만 싣는 것(제목이 곧 내용인 한 줄 소식, 월간 동향)
export const isAside = (item) => Boolean(item && item.aside && !item.withdrawn);

// 그 자료가 지난 것인지와, 카드에 적을 상태: { past, label }
export function standing(item, today) {
  const ended = item.use === "support" ? "마감" : (item.use === "training" ? "종료" : "지난 자료");
  if (item.past) return { past: true, label: ended };
  if (item.until) {
    if (today > item.until) return { past: true, label: ended };
    return { past: false, label: item.use === "training" ? `${short(item.until)} 개최` : `${short(item.until)}까지` };
  }
  if (YEARLY.has(item.use) && year(item.published) < year(today)) return { past: true, label: BYGONE };
  if (FRESH[item.use] && !within(item.published, today, FRESH[item.use])) return { past: true, label: ended };
  return { past: false, label: item.untilNote || "" };
}

const LAST = 999;
const newer = (a, b) => String(b.published || "").localeCompare(String(a.published || ""));
const place = (item) => { const at = ORIGINS.indexOf(item.origin || ORIGINS[0]); return at < 0 ? ORIGINS.length : at; };

// 한 묶음을 가른다: { now: [{ item, label }], past: [{ item, label }] }. 이어 나오는 자료(series)는 가장 새것만 지금 것이다.
export function shelve(items, today) {
  const seen = new Set();
  const now = [];
  const past = [];
  for (const item of [...items].sort(newer)) {
    const { past: over, label } = standing(item, today);
    const older = Boolean(item.series) && seen.has(item.series);
    if (over || older) past.push({ item, label: over ? label : (item.use === "support" ? BYGONE : "이전 판") });
    else now.push({ item, label });
    if (item.series) seen.add(item.series);
  }
  now.sort((a, b) => (a.item.rank || LAST) - (b.item.rank || LAST) || place(a.item) - place(b.item));   // 먼저 놓을 자료, 자료를 낸 곳의 차례. 나머지는 새것부터(정렬이 차례를 지킨다)
  return { now, past };
}

// 해마다 새로 공고하는 묶음에 올해 것이 아직 없을 때 대신 보여 줄 지난해의 공고(새해 첫머리에 칸이 비지 않게). 같은 사업은 가장 새것만 싣는다.
export function lately({ use, now, past }, today) {
  if (now.length || !YEARLY.has(use.code)) return [];
  const seen = new Set();
  return past.filter(({ item, label }) => {
    if (label !== BYGONE || Number(year(item.published)) !== Number(year(today)) - 1 || (item.series && seen.has(item.series))) return false;
    if (item.series) seen.add(item.series);
    return true;
  }).map((row) => ({ ...row, past: true }));
}

// 묶음의 차례대로 놓은 전체: [{ use, now, past, size }]. 자료가 하나도 없는 묶음은 뺀다.
export function shelves(items, uses, today) {
  const mine = (items || []).filter(isTool);
  return (uses || []).map((use) => {
    const { now, past } = shelve(mine.filter((item) => item.use === use.code), today);
    return { use, now, past, size: now.length + past.length };
  }).filter((shelf) => shelf.size);
}

// 자료를 낸 곳으로 다시 나눈다: [{ origin, rows }]
export function byOrigin(rows) {
  return ORIGINS.map((origin) => ({ origin, rows: rows.filter(({ item }) => (item.origin || ORIGINS[0]) === origin) })).filter((part) => part.rows.length);
}
