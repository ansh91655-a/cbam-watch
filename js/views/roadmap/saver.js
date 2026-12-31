// 첫 신고 일정의 달력 파일: 고른 일정의 수, 알림의 때, 내려받기 단추, 달력 앱에 추가하는 방법.
import { icsText } from "../../calendar/ics.js";
import { calendarEvents, fileName } from "../../roadmap/export.js";
import { fill, h } from "../../ui/dom.js";
import { icon } from "../../ui/icons.js";
import { saveIcs } from "../../ui/save.js";

const REMIND = [[0, "알림 없음"], [1, "1일 전"], [7, "7일 전"], [30, "30일 전"]];
const USUAL = 7;

// 방법은 각 회사의 도움말에 적힌 대로다(휴대폰은 회사의 안내가 없어 여는 방법만 적는다)
const WAYS = [
  ["구글 캘린더", "PC에서 구글 캘린더의 설정을 열고 '가져오기 및 내보내기'에서 내려받은 파일을 선택한 다음 '가져오기'를 누릅니다.", "https://support.google.com/calendar/answer/37118?hl=ko&co=GENIE.Platform%3DDesktop"],
  ["Outlook", "웹용 Outlook의 달력에서 '일정 추가'를 누르고 '파일에서 업로드'를 선택한 다음 내려받은 파일을 가져옵니다.", "https://support.microsoft.com/ko-kr/outlook/import-or-subscribe-to-a-calendar-in-outlook-com-or-outlook-on-the-web"],
  ["Mac 캘린더", "캘린더 앱의 '파일' 메뉴에서 '가져오기'를 선택하고 내려받은 파일을 엽니다.", "https://support.apple.com/guide/calendar/import-or-export-calendars-icl1023/mac"],
  ["휴대폰", "내려받은 파일을 휴대폰의 달력 앱으로 엽니다. 파일을 열 수 없는 앱이라면 PC에서 추가해 주세요.", ""],
];
const HINTS = [
  "알림은 달력 앱에 따라 표시되지 않을 수 있습니다.",
  "파일을 내려받은 뒤 변경된 일정은 달력에 자동으로 반영되지 않습니다.",
  "카카오톡에서 연 화면에서는 파일이 저장되지 않을 수 있습니다. 이때는 크롬이나 사파리에서 이 페이지를 열어 주세요.",
];

export function howTo() {
  return h("details", { class: "fold rm-how" }, [
    h("summary", { class: "fold-name", text: "달력 앱에 추가하는 방법" }),
    h("div", { class: "panel" }, [
      h("dl", { class: "rm-ways" }, WAYS.flatMap(([name, text, link]) => [
        h("dt", { text: name }),
        h("dd", {}, [h("span", { text: `${text} ` }), link ? h("a", { href: link, rel: "noopener", target: "_blank", text: "공식 도움말", "aria-label": `${name} 공식 도움말` }) : null]),
      ])),
      h("ul", { class: "rm-hints" }, HINTS.map((text) => h("li", { text }))),
    ]),
  ]);
}

// rows: 고를 수 있는 일정, picked: 고른 일정의 id(Set), onAll(on): 모두 고르거나 모두 뺄 때.
// 돌려주는 것: { node, tell() } tell은 고른 수가 바뀔 때마다 부른다.
export function saver(role, rows, picked, onAll) {
  const state = h("span", { class: "count", role: "status" });
  const said = h("p", { class: "rm-said", role: "status" });
  const all = h("button", { type: "button", class: "linklike", text: "전체 선택", onclick: () => onAll(true) });
  const none = h("button", { type: "button", class: "linklike", text: "전체 해제", onclick: () => onAll(false) });
  const remind = h("select", { id: "rm-remind" }, REMIND.map(([value, text]) => h("option", { value, selected: value === USUAL, text })));
  const button = h("button", { type: "button", class: "btn btn-main" }, [icon("addday", 17), h("span", { text: "달력 파일 내려받기" })]);

  button.addEventListener("click", () => {
    const mine = rows.filter((row) => picked.has(row.id));
    if (!mine.length) return;
    const name = fileName(role);
    const base = `${location.origin}${location.pathname}`;
    saveIcs(name, icsText(calendarEvents(mine, base), { name: `CBAM 일정(${role.name})`, remind: Number(remind.value) }));
    fill(said, h("span", { text: `일정 ${mine.length}건을 담은 파일을 내려받았습니다: ${name}` }));
  });

  function tell() {
    const size = rows.filter((row) => picked.has(row.id)).length;
    state.textContent = `선택한 일정 ${size}건`;
    all.disabled = size === rows.length;
    none.disabled = !size;
    button.disabled = !size;
    fill(said);
  }

  const node = h("div", { class: "rm-save" }, [
    h("div", { class: "rm-picks" }, [state, all, none]),
    h("div", { class: "rm-get" }, [h("label", { class: "field rm-remind", for: "rm-remind" }, [h("span", { text: "알림" }), remind]), button]),
    said,
  ]);
  return { node, tell };
}
