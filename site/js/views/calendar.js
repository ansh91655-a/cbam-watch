// 일정. 맨 위에 한 해를 한 줄로 그린 일정선, 그 아래에 달력. 출처에 날짜가 적혀 있는 일정만 싣는다.
// #calendar-2027.일정의 번호로 오면 그 일정으로 옮겨 가 잠깐 표시한다(사이트 검색의 결과가 이 주소로 보낸다).
// #calendar-2027.role-verifier처럼 오면 의무 일정을 그 역할의 것만 보여 준다(역할을 바꾸면 주소도 따라 바뀐다).
import { roleIn, roleTarget } from "../calendar/roles.js";
import * as data from "../data.js";
import { figureSection } from "../figure/section.js";
import { rename } from "../router.js";
import { band } from "../ui/band.js";
import { fill, h } from "../ui/dom.js";
import { koreanDate, today } from "../ui/format.js";
import { eventId, monthGrid } from "../ui/monthgrid.js";
import { groupTabs } from "../ui/tabs.js";
import { yearLine } from "../ui/yearline.js";
import { dutyList } from "./calendar/duties.js";

// 그 번호의 일정(달력의 일정이나 의무 일정)이 적힌 곳으로 옮겨 가 잠깐 표시한다.
function flash(id) {
  const target = document.getElementById(id);
  if (!target) return;
  const fold = target.closest("details");
  if (fold) fold.open = true;   // 접어 둔 지난 의무 일정
  const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  target.scrollIntoView({ block: "center", behavior: calm ? "auto" : "smooth" });
  target.dataset.flash = "true";
  target.focus({ preventScroll: true });
  setTimeout(() => { delete target.dataset.flash; }, 2200);
}

const show = (event) => flash(eventId(event));

export async function render(main, arg) {
  const [asked, target = ""] = String(arg || "").split(".");
  const [events, duties, refs] = await Promise.all([data.events(), data.duties(), data.refs()]);
  const role = roleIn(target, duties.roles);
  const now = today();
  const thisYear = Number(now.slice(0, 4));
  const years = [...new Set([thisYear, ...events.map((event) => Number(String(event.date).slice(0, 4)))])].filter(Boolean).sort();
  const year = years.includes(Number(asked)) ? Number(asked) : thisYear;
  const mine = events.filter((event) => String(event.date).startsWith(`${year}-`));
  const upcoming = (event) => String(event.date) >= now.slice(0, String(event.date).length);
  const ahead = mine.filter(upcoming).length;
  // 보고 있는 해에 남은 일정이 없으면 다음 일정이 있는 해로 가는 길을 보여 준다.
  const next = events.filter(upcoming).sort((a, b) => String(a.date).localeCompare(String(b.date)))[0];
  const nextYear = next ? Number(String(next.date).slice(0, 4)) : null;

  fill(main,
    band("일정", "출처에 날짜가 명시된 일정만 수록하고, 언론 보도로만 확인된 날짜는 '보도 기준'으로 표시합니다. 일정은 변경될 수 있으니 원문에서 확인해 주세요.", groupTabs("calendar"), "hb-cycle"),
    h("div", { class: "year-nav" }, [
      h("h2", { class: "year", text: `${year}년` }),
      h("nav", { class: "chips", "aria-label": "연도" }, years.map((value) => h("a", { class: "chip", href: `#calendar-${value}`, "aria-current": value === year ? "true" : null, text: `${value}년` }))),
      h("span", { class: "count", text: `일정 ${mine.length}건${year >= thisYear ? `, 앞으로 ${ahead}건` : ""}` }),
      !ahead && next && nextYear !== year ? h("a", { class: "next-hint", href: `#calendar-${nextYear}`, text: `다음 일정은 ${koreanDate(next.date)} ${next.title}` }) : null,
    ]),
    h("section", { class: "stack", "aria-label": `${year}년 일정선` }, yearLine(events, year, now, show)),
    // 법령에 날짜가 적힌 의무(실무 달력). 역할을 고르면 주소만 바꿔 둔다(다시 그리지 않는다)
    dutyList(duties, year, now, role, (key) => rename(`#calendar-${year}${key ? `.${roleTarget(key)}` : ""}`), refs.duties),
    h("section", { class: "stack", "aria-label": `${year}년 달력` }, monthGrid(events, year, now, show)),
    figureSection("h-cycle", "매년 반복되는 기한", "cycle.year", { lead: "CBAM 규정이 정한 기한 중 매년 반복되는 것입니다. 항목을 선택하면 해설서의 설명으로 이동합니다." }),
  );
  if (role) {
    // 역할을 골라 온 주소: 의무 일정으로 옮겨 간다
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
