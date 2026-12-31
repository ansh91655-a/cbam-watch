// 첫 화면의 큰 머리에서 차례로 넘어가는 네 장면에 적을 것을 고른다: 주요 소식, 인증서 가격, 입법 진행, 신고 기한.
// 장면마다 그 내용이 보이는 실제 사진을 하나씩 정해 두고, 글은 그날의 게시 자료에서 가져온다. 적을 자료가 없는 장면은 뺀다.
// 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_scenes.py).
import { byInterest, isNext, latest } from "../rules/latest.js";
import { countdown, koreanDate, price, signed } from "../ui/format.js";

const LAW_GROUP = "eu-pending";   // 입법 장면(사진은 유럽의회 본회의장)에 놓을 규제의 묶음: 진행 중인 EU 입법
const FILING = /신고서.*제출/;     // 신고 기한 장면에 놓을 일정: CBAM 신고서를 내는 날

function newsScene(item, dateOf) {
  if (!item) return null;
  return { key: "news", photo: "busan", name: "주요 소식", fact: item.title, when: `${koreanDate(dateOf(item))}${item.published ? "" : " 수록"}`, title: item.title, note: "", href: `#item-${item.id}`, more: "자세히 보기" };
}

function priceScene(book, todayIso) {
  const rows = (book && book.prices) || [];
  const now = rows[rows.length - 1];
  if (!now) return null;
  const before = rows[rows.length - 2];
  const unit = book.unit || "유로";
  const next = (book.upcoming || []).find((row) => row.published && row.published >= todayIso);   // 게시일이 지났는데 아직 받지 못한 값은 다음 게시로 적지 않는다
  return {
    key: "price", photo: "eurocoin", name: "인증서 가격", fact: `${price(now.value)} ${unit}`, when: now.label, title: `CBAM 인증서 가격 ${price(now.value)} ${unit}`,
    note: [before ? `직전 대비 ${signed(now.value - before.value)}` : "", next ? `다음 게시 ${koreanDate(next.published)}` : ""].filter(Boolean).join(", "), href: "#price", more: "가격 추이 보기",
  };
}

function lawScene(rules, todayIso) {
  const rule = byInterest((rules || []).filter((one) => one.group === LAW_GROUP && one.tone === "progress"), todayIso)[0];
  if (!rule) return null;
  const last = latest(rule, todayIso);
  return {
    key: "law", photo: "chamber", name: "입법 진행", fact: rule.stage, when: rule.stage, title: rule.name,
    note: last ? `${last.label} ${koreanDate(last.date)}${isNext(rule, todayIso) ? `, ${last.text}` : ""}` : "", href: `#rules-${rule.id}`, more: "진행 상황 보기",
  };
}

function filingScene(events, todayIso) {
  const event = (events || []).filter((one) => one.kind === "기한" && !one.minor && String(one.date).length === 10 && one.date >= todayIso && FILING.test(one.title))
    .sort((a, b) => a.date.localeCompare(b.date))[0];
  if (!event) return null;
  return { key: "filing", photo: "duedate", name: "신고 기한", fact: countdown(event.date), when: countdown(event.date), title: event.title, note: koreanDate(event.date), href: "#roadmap", more: "기한까지의 일정 보기" };
}

// lead: 가장 먼저 보일 소식, dateOf: 소식의 날짜를 주는 함수
export function scenesOf({ lead, dateOf, book, rules, events, todayIso }) {
  return [newsScene(lead, dateOf), priceScene(book, todayIso), lawScene(rules, todayIso), filingScene(events, todayIso)].filter(Boolean);
}
