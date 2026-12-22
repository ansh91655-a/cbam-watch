// 실무 달력: 법령에 날짜가 적힌 의무를 그해의 차례대로 보여 준다. 의무마다 누가 하는 일인지, 생산자가 준비할 것, 근거 조문을 붙인다(dutyday.js).
// 앞으로 올 의무를 먼저 펼쳐 두고, 올해의 지난 의무는 접어 둔다. 지난해의 목록은 모두 지난 것이므로 접지 않는다.
// 역할(신고인·수입자, 제3국 사업자, 검증기관, 영국 수입자)을 골라 그 역할의 일정만 볼 수 있다(calendar/roles.js).
import { forRole, tally } from "../../calendar/roles.js";
import { byDay, isAhead } from "../../calendar/upcoming.js";
import { fill, h } from "../../ui/dom.js";
import { koreanDate } from "../../ui/format.js";
import { icon } from "../../ui/icons.js";
import { dutyDay } from "./dutyday.js";

// 이 해에 남은 의무가 없을 때: 다음 의무가 언제인지 적고 그 의무로 보낸다
function finished(year, next) {
  return h("p", { class: "duty-finished" }, [
    h("span", { text: `${year}년 의무 일정은 모두 지났습니다.` }),
    next ? h("a", { href: `#calendar-${next.date.slice(0, 4)}.duty-${next.id}`, text: `다음 의무 일정: ${koreanDate(next.date)} ${next.title}` }) : null,
  ]);
}

// 그해의 의무 일정 구역. 그해에 의무가 없으면 null.
// role은 처음에 고를 역할(없으면 모두), onRole은 역할을 바꿀 때 부르는 함수(주소를 고친다),
// refs는 의무마다 근거 조문을 사이트의 규정 원문으로 잇는 자료({ 의무 id: [{ act, part, label }] })
export function dutyList(book, year, todayIso, role = "", onRole = () => {}, refs = {}) {
  const every = book.duties || [];
  const mine = every.filter((duty) => String(duty.date).startsWith(`${year}-`));
  if (!mine.length) return null;
  const folds = String(year) === todayIso.slice(0, 4);
  const roles = tally(mine, book.roles);
  const state = { role: roles.some((one) => one.key === role) ? role : "" };
  const list = h("ol", { class: "duty-list" });
  const past = h("ol", { class: "duty-list" });
  const pastName = h("summary", { class: "fold-name" });
  const fold = h("details", { class: "duty-past" }, [pastName, past]);
  const done = h("div");
  const size = h("span", { class: "count", role: "status" });
  const about = h("p", { class: "duty-role-about" });
  const none = h("p", { class: "empty", hidden: true, text: "이 연도에는 해당 역할의 의무 일정이 없습니다." });
  const buttons = [{ key: "", name: "전체", size: mine.length }, ...roles].map((one) => {
    const button = h("button", { class: "chip", type: "button", "aria-pressed": "false" }, [h("span", { text: one.name }), h("span", { class: "n", text: one.size })]);
    button.addEventListener("click", () => { state.role = one.key; onRole(one.key); draw(); });
    return [one.key, button];
  });
  const days = (duties) => byDay(duties).map(({ date, events }) => dutyDay(date, events, todayIso, refs));

  function draw() {
    const shown = forRole(mine, state.role);
    const ahead = shown.filter((duty) => isAhead(duty, todayIso));
    const gone = folds ? shown.filter((duty) => !isAhead(duty, todayIso)) : [];
    fill(list, days(folds ? ahead : shown));
    fill(past, days(gone));
    pastName.textContent = `지난 의무 일정 ${gone.length}건`;
    fold.hidden = !gone.length;
    fill(done, folds && gone.length && !ahead.length ? finished(year, forRole(every, state.role).filter((duty) => isAhead(duty, todayIso)).sort((a, b) => a.date.localeCompare(b.date))[0]) : null);
    size.textContent = `${shown.length}건${ahead.length && ahead.length < shown.length ? `, 앞으로 ${ahead.length}건` : ""}`;
    about.textContent = (roles.find((one) => one.key === state.role) || {}).about || "";
    about.hidden = !about.textContent;
    none.hidden = shown.length > 0;
    for (const [key, button] of buttons) button.setAttribute("aria-pressed", String(key === state.role));
  }

  draw();
  return h("section", { class: "stack duty-sec", "aria-labelledby": "h-duty", id: "duties" }, [
    h("div", { class: "sec-head" }, [h("h3", { id: "h-duty", text: "의무 일정" }), size]),
    h("p", { class: "duty-note", text: book.note || "" }),
    h("p", { class: "prep-links" }, [
      h("a", { href: "#roadmap" }, [icon("roadmap", 15), h("span", { text: "첫 신고까지의 일정과 달력 파일" })]),
      h("a", { href: "#prepare" }, [icon("checklist", 15), h("span", { text: "역할별 준비 목록" })]),
    ]),
    roles.length > 1 ? h("div", { class: "chips duty-roles", role: "group", "aria-label": "역할 선택" }, buttons.map(([, button]) => button)) : null,
    about,
    done,
    list,
    fold,
    none,
  ]);
}
