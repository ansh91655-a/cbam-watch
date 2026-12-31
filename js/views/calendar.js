// 일정. 맨 위에 가장 가까운 일정과 기한, 그 아래에 한 해를 한 줄로 그린 일정선, 이어서 월별 일정. 출처에 날짜가 적혀 있는 일정만 싣는다.
// 의무 일정(법령에 날짜가 적힌 것)과 그 밖의 일정(가격 게시, 입법 일정)을 한 목록에 모은다(calendar/agenda.js).
// 주소에 해가 없으면(#calendar) 가장 가까운 일정이 있는 해를 연다.
// #calendar-2027.일정의 번호로 오면 그 일정으로 옮겨 가 잠깐 표시한다(사이트 검색의 결과가 이 주소로 보낸다).
// #calendar-2027.role-verifier처럼 오면 그 역할의 일정만 보여 준다(역할을 바꾸면 주소도 따라 바뀐다).
import { entriesOf, landingYear } from "../calendar/agenda.js";
import { roleIn, roleTarget } from "../calendar/roles.js";
import * as data from "../data.js";
import { figureSection } from "../figure/section.js";
import { keepRole } from "../prepare/role.js";
import { goalOf, roleOf } from "../roadmap/plan.js";
import { rename } from "../router.js";
import { band } from "../ui/band.js";
import { fill, h } from "../ui/dom.js";
import { today } from "../ui/format.js";
import { icon } from "../ui/icons.js";
import { eventId } from "../ui/monthgrid.js";
import { groupTabs } from "../ui/tabs.js";
import { unloaded } from "../ui/unloaded.js";
import { yearLine } from "../ui/yearline.js";
import { agenda } from "./calendar/agenda.js";
import { nextUp } from "./calendar/next.js";

// 그 번호의 일정(ev-…)이나 의무(duty-…)가 적힌 곳으로 옮겨 가 잠깐 표시한다.
function flash(id) {
  const found = document.getElementById(id);
  if (!found) return;
  const target = found.closest(".ag-item") || found;
  const fold = target.closest("details");
  if (fold) fold.open = true;   // 접어 둔 지난 일정
  const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  target.scrollIntoView({ block: "center", behavior: calm ? "auto" : "smooth" });
  target.dataset.flash = "true";
  target.focus({ preventScroll: true });
  setTimeout(() => { delete target.dataset.flash; }, 2200);
}

export async function render(main, arg) {
  const [asked, target = ""] = String(arg || "").split(".");
  const [events, duties, refs, roads] = await Promise.all([data.events(), data.duties(), data.refs(), data.roadmap(), data.figures()]);
  const lead = "출처에 날짜가 명시된 일정만 수록하고, 언론 보도로만 확인된 날짜는 '보도 기준'으로 표시합니다. 일정은 변경될 수 있으니 원문에서 확인해 주세요.";
  const head = band("일정", lead, groupTabs("calendar"), "hb-cycle");
  if (data.missed("events") || data.missed("duties")) {   // 받지 못한 것을 '일정이 없다'로 읽히게 하지 않는다
    fill(main, head, unloaded("일정을"));
    return "";
  }
  const role = roleIn(target, duties.roles);
  const now = today();
  const thisYear = Number(now.slice(0, 4));
  const years = [...new Set([thisYear, ...events.map((event) => Number(String(event.date).slice(0, 4)))])].filter(Boolean).sort();
  const year = years.includes(Number(asked)) ? Number(asked) : landingYear(entriesOf(events, duties.duties), now);
  const first = roleOf("declarant", roads.roles);   // 첫 CBAM 신고의 기한은 신고인·수입자의 것이다

  // 일정선의 점과 달력의 날을 누르면 그 일정으로 간다. 고른 역할의 목록에 없는 일정이면 먼저 '전체'로 바꾼다.
  function show(event) {
    if (!document.getElementById(eventId(event))) list.showAll();
    flash(eventId(event));
  }
  // 역할을 고르면 주소만 바꿔 둔다(다시 그리지 않는다)
  const list = agenda(events, duties, year, now, { role, onRole: (key) => {
    rename(`#calendar-${year}${key ? `.${roleTarget(key)}` : ""}`);
    if (key) keepRole(key);   // 준비 목록과 첫 신고 일정이 이 역할로 열린다
  }, onPick: show, refs: refs.duties || {} });

  fill(main,
    head,
    nextUp(entriesOf(events, duties.duties), first ? goalOf(first, duties.duties, now) : null, now),
    h("div", { class: "year-nav" }, [
      h("h2", { class: "year", text: `${year}년` }),
      h("nav", { class: "chips", "aria-label": "연도" }, years.map((value) => h("a", { class: "chip", href: `#calendar-${value}`, "aria-current": value === year ? "true" : null, text: `${value}년` }))),
      h("p", { class: "year-ways" }, [
        h("a", { href: "#roadmap" }, [icon("roadmap", 15), h("span", { text: "첫 신고 일정과 달력 파일" })]),
        h("a", { href: "#prepare" }, [icon("checklist", 15), h("span", { text: "역할별 준비 목록" })]),
      ]),
    ]),
    h("section", { class: "stack", "aria-label": `${year}년 일정선` }, yearLine(events, year, now, show)),
    list.node,
    figureSection("h-cycle", "매년 반복되는 기한", "cycle.year", { lead: "CBAM 규정이 정한 기한 중 매년 반복되는 것입니다. 항목을 선택하면 해설서의 설명으로 이동합니다." }),
  );
  if (role) {
    // 역할을 골라 온 주소: 월별 일정으로 옮겨 간다
    setTimeout(() => { const node = document.getElementById("duties"); if (node) node.scrollIntoView({ block: "start" }); }, 0);
  } else if (/^[\w-]+$/.test(target)) {
    // 길잡이가 화면을 맨 위로 옮긴 뒤에 그 일정으로 간다. 한 번 표시한 뒤에는 주소에서 번호를 뗀다
    // (뒤로 가기로 돌아왔을 때 보던 자리로 가고, 다시 표시하지 않게).
    setTimeout(() => {
      flash(target);
      rename(`#calendar-${year}`);
    }, 0);
  }
  return asked ? `${year}년 일정` : "";
}
