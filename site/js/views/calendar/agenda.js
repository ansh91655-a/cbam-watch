// 일정 화면의 '월별 일정': 달마다 왼쪽에 달력, 오른쪽에 그달의 일정을 놓는다. 일정이 없는 달은 한 줄로 줄인다.
// 올해는 앞으로의 일정을 먼저 펼쳐 두고 지난 일정은 접어 둔다. 역할(신고인·수입자, 제3국 사업자, 검증기관, 영국 수입자)을 골라 그 역할의 의무 일정만 볼 수 있다.
import { entriesOf, monthRuns, ofRole, split } from "../../calendar/agenda.js";
import { roleName, tally } from "../../calendar/roles.js";
import { inOrder } from "../../prepare/role.js";
import { byDay } from "../../calendar/upcoming.js";
import { fill, h } from "../../ui/dom.js";
import { monthGrid } from "../../ui/monthgrid.js";
import { dayRow } from "./entry.js";

const monthNo = (entry) => Number(String(entry.date).slice(5, 7));

// look: 두루 쓰는 것 { year, todayIso, refs, onPick, role }. marked는 달력에 표시할 일정
function month(run, marked, look) {
  const [first] = run.months;
  const { year, todayIso } = look;
  if (!run.entries.length) {
    return h("div", { class: "ag-none" }, [h("h3", { text: run.months.map((one) => `${one}월`).join(" · ") }), h("p", { text: "일정 없음" })]);
  }
  return h("section", { class: "ag-month", "aria-label": `${year}년 ${first}월 일정` }, [
    h("div", { class: "ag-side" }, [
      h("h3", {}, [h("span", { text: `${year}년 ${first}월` }), h("small", { text: `${run.entries.length}건` })]),
      monthGrid(year, first, marked, todayIso, look.onPick),
    ]),
    h("ol", { class: "ag-days" }, byDay(run.entries).map(({ date, events }) => dayRow(date, events, look))),
  ]);
}

// 보여 줄 달의 범위: 올해의 앞으로의 일정은 이번 달부터, 지난 일정은 이번 달까지. 그 밖의 해는 열두 달 모두.
function panel(entries, marked, look, [from, to] = [1, 12]) {
  return h("div", { class: "ag-panel" }, monthRuns(entries, from, to).map((run) => month(run, marked, look)));
}

// 이 해에 남은 일정이 없거나 적을 때: 다음 해로 잇는다
function onward(every, year, role) {
  const after = ofRole(every, role).filter((one) => String(one.date).startsWith(`${year + 1}-`));
  if (!after.length) return null;
  return h("p", { class: "ag-onward" }, h("a", { href: `#calendar-${year + 1}${role ? `.role-${role}` : ""}`, text: `${year + 1}년 일정 ${after.length}건 보기` }));
}

// role은 처음에 고를 역할(없으면 모두), onRole은 역할을 바꿀 때 부르는 함수(주소를 고친다), onPick은 달력의 날을 누를 때,
// refs는 의무마다 근거 조문을 사이트의 규정 원문으로 잇는 자료({ 의무 id: [{ act, part, label }] })
// 돌려주는 것: { node, showAll } showAll은 고른 역할을 풀고 '전체'를 보이는 함수
export function agenda(events, book, year, todayIso, { role = "", onRole = () => {}, onPick = () => {}, refs = {} } = {}) {
  const every = entriesOf(events, book.duties);
  const mine = every.filter((one) => String(one.date).startsWith(`${year}-`));
  const roles = tally(mine.map((one) => one.duty).filter(Boolean), inOrder(book.roles));
  const state = { role: roles.some((one) => one.key === role) ? role : "" };
  const thisMonth = Number(todayIso.slice(5, 7));
  const current = String(year) === todayIso.slice(0, 4);
  const size = h("span", { class: "count", role: "status" });
  const about = h("p", { class: "ag-about" });
  const title = h("h2", { id: "h-agenda" });
  const pastName = h("summary", { class: "fold-name" });
  const pastBody = h("div");
  const fold = h("details", { class: "ag-past" }, [pastName, pastBody]);
  const body = h("div", { class: "ag-body" });
  const buttons = [{ key: "", name: "전체", size: mine.length }, ...roles].map((one) => {
    const button = h("button", { class: "chip", type: "button", "aria-pressed": "false" }, [h("span", { text: roleName(one) }), h("span", { class: "n", text: one.size })]);
    button.addEventListener("click", () => choose(one.key));
    return [one.key, button];
  });

  function choose(key) {
    state.role = key;
    onRole(key);
    draw();
  }

  function draw() {
    const chosen = roles.find((one) => one.key === state.role);
    const look = { year, todayIso, refs, onPick, role: state.role };
    const shown = ofRole(mine, state.role);
    const { past, ahead } = split(shown, year, todayIso);
    fill(pastBody, past.length ? panel(past, shown, look, [monthNo(past[0]), monthNo(past[past.length - 1])]) : null);
    pastName.textContent = `지난 일정 ${past.length}건`;
    fold.hidden = !past.length;
    fill(body, ahead.length ? panel(ahead, shown, look, current ? [thisMonth, monthNo(ahead[ahead.length - 1])] : [1, 12])
      : h("p", { class: "empty", text: current && past.length ? `${chosen ? "해당 역할의 " : ""}${year}년 ${chosen ? "의무 " : ""}일정은 모두 지났습니다.` : "이 연도에는 해당 일정이 없습니다." }), current ? onward(every, year, state.role) : null);
    size.textContent = `${shown.length}건${current && past.length ? `, 앞으로 ${ahead.length}건` : ""}`;
    title.textContent = chosen ? "월별 의무 일정" : "월별 일정";
    about.textContent = chosen ? `${chosen.about || ""} 의무 일정만 표시합니다. 가격 게시, 입법 일정 등 다른 일정은 '전체'에서 확인할 수 있습니다.`.trim() : "";
    about.hidden = !chosen;
    for (const [key, button] of buttons) button.setAttribute("aria-pressed", String(key === state.role));
  }

  draw();
  const node = h("section", { class: "stack ag", "aria-labelledby": "h-agenda", id: "duties" }, [
    h("div", { class: "sec-head" }, [title, size]),
    roles.length > 1 ? h("div", { class: "chips ag-roles", role: "group", "aria-label": "역할 선택" }, buttons.map(([, button]) => button)) : null,
    about,
    fold,
    body,
    book.note ? h("p", { class: "ag-note" }, [h("b", { text: "의무 일정" }), h("span", { text: book.note })]) : null,
  ]);
  return { node, showAll: () => choose("") };
}
