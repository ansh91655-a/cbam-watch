// 첫 신고 일정. 역할(신고인·수입자, 제3국 사업자, 검증기관, 영국 수입자)을 고르면 첫 신고까지의 일정을 한 줄의 그림과 날짜별 목록으로 보여 주고, 고른 일정을 달력 파일로 내보낸다.
// 날짜와 글은 의무 일정(duties.json)과 게시된 일정(events.json)에서, 기간의 띠와 역할의 목표는 첫 신고 일정의 자료(roadmap.json)에서 온다. 나누는 셈은 js/roadmap/이 한다.
// 수치 칸은 roadmap/stats.js, 띠와 설명은 bars.js, 날짜별 목록은 row.js, 달력 파일은 saver.js가 짓는다.
// 주소: #roadmap(보던 역할. 처음이면 제3국 사업자. js/prepare/role.js), #roadmap-<역할>
import { roleName } from "../calendar/roles.js";
import * as data from "../data.js";
import { hrefOf as prepareHref, itemsOf } from "../prepare/plan.js";
import { inOrder, keepRole, startRole } from "../prepare/role.js";
import { lanesOf } from "../roadmap/bars.js";
import { goalOf, roleHref, roleOf, rowsOf, windowOf } from "../roadmap/plan.js";
import { rename } from "../router.js";
import { band } from "../ui/band.js";
import { empty, fill, h } from "../ui/dom.js";
import { koreanDate, today } from "../ui/format.js";
import { icon } from "../ui/icons.js";
import { groupTabs } from "../ui/tabs.js";
import { unloaded } from "../ui/unloaded.js";
import { timeLine } from "../ui/yearline.js";
import { bars, periodList } from "./roadmap/bars.js";
import { dayList } from "./roadmap/row.js";
import { howTo, saver } from "./roadmap/saver.js";
import { stats } from "./roadmap/stats.js";

const TITLE = "첫 CBAM 신고까지의 일정";
const FLASH_MS = 2200;
// 역할마다 이어지는 해설서의 절
const GUIDES = { declarant: ["cycle.first-year", "2026년 수입분의 첫 신고"], operator: ["embedded.reporting-period", "보고기간"], verifier: ["verification", "검증"], uk: ["uk.dates", "영국 CBAM의 주요 날짜"] };

// 그림에서 누른 일정의 줄로 옮겨 가 잠깐 표시한다(접어 둔 지난 일정이면 편다)
function reach(row) {
  const node = document.getElementById(`rm-${row.id}`);
  if (!node) return;
  const fold = node.closest("details");
  if (fold) fold.open = true;
  const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  node.scrollIntoView({ block: "center", behavior: calm ? "auto" : "smooth" });
  node.dataset.flash = "true";
  node.focus({ preventScroll: true });
  setTimeout(() => { delete node.dataset.flash; }, FLASH_MS);
}

// 날짜가 정해지지 않은 준비 사항: 준비 목록의 항목으로 잇는다
function undated(role, plan) {
  const mine = itemsOf((plan.roles || []).find((one) => one.key === role.key));
  const items = (role.undated || []).map((id) => mine.find((item) => item.id === id)).filter(Boolean);
  if (!items.length) return null;
  return h("section", { class: "stack", "aria-labelledby": "h-rm-undated" }, [
    h("div", { class: "sec-head" }, [h("h2", { id: "h-rm-undated", text: "날짜가 정해지지 않은 준비 사항" }), h("span", { class: "count", text: `${items.length}건` })]),
    h("p", { class: "rm-sub", text: "법령에 날짜가 정해져 있지 않지만 신고 전에 확인해야 할 사항입니다. 선택하면 준비 목록의 설명으로 이동합니다." }),
    h("ul", { class: "rm-undated" }, items.map((item) => h("li", {}, h("a", { href: prepareHref(role.key, item.id) }, [icon("checklist", 16), h("span", { text: item.title })])))),
  ]);
}

export async function render(main, arg) {
  const [book, dutyBook, events, plan, refs] = await Promise.all([data.roadmap(), data.duties(), data.events(), data.prepare(), data.refs()]);
  const roles = book.roles || [];
  const role = roleOf(arg, roles, startRole(roles));
  const now = today();
  const goal = role ? goalOf(role, dutyBook.duties, now) : null;
  const head = band(TITLE, book.lead || "", groupTabs("roadmap"), "roadmap");
  if (!goal) {
    fill(main, head, unloaded("일정을"));
    return TITLE;
  }
  if (arg !== role.key) rename(roleHref(role.key));   // 역할을 주소에 적어 둔다(뒤로 가기로 돌아오면 그 역할이 보이게)
  keepRole(role.key);
  const name = goal.first ? "첫 신고" : "다음 신고";
  const span = windowOf(goal, now);
  const rows = rowsOf(role, dutyBook.duties, events, goal, span, now);
  const lanes = lanesOf(book.periods, role.key, span);
  const ahead = [...rows.before, ...rows.after];
  const known = refs.duties || {};
  const picked = new Set(ahead.map((row) => row.id));
  const pick = { has: (id) => picked.has(id), toggle: (id, on) => { if (on) picked.add(id); else picked.delete(id); save.tell(); } };
  const save = saver(role, ahead, picked, (on) => {
    for (const row of ahead) if (on) picked.add(row.id); else picked.delete(row.id);
    for (const box of main.querySelectorAll(".rm-list .prep-box")) box.checked = on;
    save.tell();
  });
  const [first, last] = [span.months[0], span.months[span.months.length - 1]];
  const [guide, guideName] = GUIDES[role.key] || ["cycle", "연간 일정"];

  fill(main,
    head,
    h("nav", { class: "chips prep-roles", "aria-label": "역할 선택" }, inOrder(roles).map((one) =>
      h("a", { class: "chip", href: roleHref(one.key), "aria-current": one.key === role.key ? "true" : null, text: roleName(one) }))),
    role.about ? h("p", { class: "prep-about", text: role.about }) : null,
    stats(goal, rows, name),
    h("section", { class: "stack rm-chart", "aria-labelledby": "h-rm-chart" }, [
      h("div", { class: "sec-head" }, [h("h2", { id: "h-rm-chart", text: "기간과 기한" }), h("span", { class: "count", text: `${first.year}년 ${first.month}월 ~ ${last.year}년 ${last.month}월` })]),
      timeLine([...rows.past, ...ahead], span, now, reach, { plain: "시행", below: bars(lanes), hint: "점을 선택하면 아래 목록의 설명으로 이동합니다." }),
      periodList(lanes),
    ]),
    h("section", { class: "stack", "aria-labelledby": "h-rm-list" }, [
      h("div", { class: "sec-head" }, [h("h2", { id: "h-rm-list", text: "날짜별 일정" }), h("span", { class: "count", text: `${koreanDate(goal.duty.date)}까지 ${rows.before.length}건` })]),
      ahead.length ? save.node : null,
      howTo(),
      rows.before.length ? dayList(rows.before, known, now, pick) : empty("남은 일정이 없습니다."),
    ]),
    rows.after.length ? h("section", { class: "stack", "aria-labelledby": "h-rm-after" }, [
      h("div", { class: "sec-head" }, [h("h2", { id: "h-rm-after", text: `${name} 이후` }), h("span", { class: "count", text: `${last.year}년 말까지 ${rows.after.length}건` })]),
      dayList(rows.after, known, now, pick),
    ]) : null,
    rows.past.length ? h("details", { class: "fold rm-past" }, [
      h("summary", { class: "fold-name" }, [h("span", { text: "지난 일정" }), h("span", { class: "count", text: `${rows.past.length}건` })]),
      dayList(rows.past, known, now),
    ]) : null,
    undated(role, plan),
    h("p", { class: "prep-note", text: book.note || "" }),
    h("p", { class: "prep-links" }, [
      h("a", { href: prepareHref(role.key) }, [icon("checklist", 15), h("span", { text: `${role.name}의 준비 목록` })]),
      h("a", { href: `#calendar-${(ahead[0] || goal.duty).date.slice(0, 4)}.role-${role.key}` }, [icon("calendar", 15), h("span", { text: `${role.name}의 의무 일정` })]),
      h("a", { href: `#handbook-${guide}` }, [icon("guide", 15), h("span", { text: `해설서: ${guideName}` })]),
    ]),
  );
  save.tell();
  return `${TITLE}: ${role.name}`;
}
