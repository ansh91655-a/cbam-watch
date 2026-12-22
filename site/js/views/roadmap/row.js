// 첫 신고 일정의 한 날: 왼쪽에 날짜와 남은 날 수, 오른쪽에 그날의 일정을 차례로 놓는다. 앞으로의 일정에는 달력 파일에 담을지 고르는 칸이 있다.
import { byDay } from "../../calendar/upcoming.js";
import { repeatName } from "../../calendar/repeat.js";
import { h } from "../../ui/dom.js";
import { countdown, koreanDate } from "../../ui/format.js";
import { icon } from "../../ui/icons.js";
import { basisLine } from "./basis.js";

// 앞에 적은 일정과 설명이 같은 것(분기마다 돌아오는 기준일)은 설명을 되풀이하지 않고 앞의 일정의 이름을 적는다: Map(일정의 id → 앞의 일정의 이름)
function repeats(rows) {
  const told = new Map();
  const found = new Map();
  for (const row of rows) {
    if (!row.text) continue;
    if (told.has(row.text)) found.set(row.id, told.get(row.text)); else told.set(row.text, row.title);
  }
  return found;
}

// pick: { has(id), toggle(id, on) } 달력 파일에 담을 일정을 고르는 것. 지난 일정에는 주지 않는다. same: 설명이 같은 앞 일정의 이름
function entry(row, refs, pick, same) {
  const box = pick ? h("input", { type: "checkbox", class: "prep-box", "aria-label": `달력 파일에 포함: ${row.title}`, "aria-describedby": `rm-when-${row.date}`, checked: pick.has(row.id) || null }) : null;
  if (box) box.addEventListener("change", () => pick.toggle(row.id, box.checked));
  return h("article", { class: "rm-row", id: `rm-${row.id}`, tabindex: "-1", "data-goal": row.goal ? "true" : null, "data-plain": pick ? null : "true" }, [
    box ? h("label", { class: "prep-check" }, box) : null,
    h("div", { class: "prep-body" }, [
      h("h3", { class: "prep-head" }, [
        h("strong", { text: row.title }),
        h("span", { class: "duty-tags" }, [
          h("span", { class: "pill", "data-tone": row.kind === "기한" ? "due" : null, text: row.kind === "가격" ? "가격 게시" : row.kind }),
          row.repeat ? h("span", { class: "pill", text: repeatName(row) }) : null,
        ]),
      ]),
      row.text ? h("p", { class: "prep-text", text: same ? `앞의 '${same}' 설명을 참고해 주세요.` : row.text }) : null,
      row.note ? h("p", { class: "prep-text prep-noted" }, [h("b", { text: row.note.name }), h("span", { text: row.note.text })]) : null,
      h("div", { class: "prep-ways" }, [
        same ? null : row.duty ? basisLine(row, refs[row.id]) : basisLine(row, null, "출처", "price"),
        h("p", { class: "prep-more" }, h("a", { href: row.href }, [icon("calendar", 14), h("span", { text: "일정에서 보기" })])),
      ]),
    ]),
  ]);
}

// rows를 날마다 묶어 목록으로. refs는 { 의무 id: 근거 조문 }
export function dayList(rows, refs, todayIso, pick = null) {
  const same = repeats(rows);
  return h("ol", { class: "rm-list" }, byDay(rows).map(({ date, events }) => h("li", { class: "rm-day", "data-past": date < todayIso ? "true" : null, "data-kind": events.some((one) => one.kind === "기한") ? "기한" : null }, [
    h("p", { class: "rm-when", id: `rm-when-${date}` }, [
      h("time", { class: "rm-date", datetime: date, text: koreanDate(date) }),
      h("span", { class: "rm-left", text: countdown(date) }),
    ]),
    h("div", { class: "rm-stack" }, events.map((row) => entry(row, refs, pick, same.get(row.id)))),
  ])));
}
