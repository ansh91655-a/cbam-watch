// 큰 머리 아래쪽의 '앞으로 12개월 일정'. 일정 화면의 연간 일정선(ui/yearline.js)을 이번 달부터 열두 달로 그린다.
// 앞으로의 것만 그리고, 시행과 행사 일정, 분기마다 돌아오는 의무(minor)는 넣지 않는다(기한, 입법, 가격 게시만). 이름표나 점을 누르면 일정 화면의 그 일정으로 간다.
import { ahead as aheadSpan } from "../../calendar/span.js";
import { isAhead } from "../../calendar/upcoming.js";
import { h } from "../../ui/dom.js";
import { today } from "../../ui/format.js";
import { icon } from "../../ui/icons.js";
import { eventHref } from "../../ui/monthgrid.js";
import { timeLine } from "../../ui/yearline.js";

export const LEFT_OUT = ["시행", "행사"];
const LABELS = 7;   // 이름표는 다가오는 기한부터 일곱 개까지. 나머지 일정은 점으로만 두고 누르면 일정 화면으로 간다

const open = (event) => { location.hash = eventHref(event); };

export function ahead(events) {
  const now = today();
  const span = aheadSpan(now);
  const shown = events.filter((event) => !LEFT_OUT.includes(event.kind) && !event.minor && isAhead(event, now));
  const first = span.months[0];
  const last = span.months[span.months.length - 1];
  return h("section", { class: "ahead", "aria-label": `앞으로 12개월 일정(${first.year}년 ${first.month}월~${last.year}년 ${last.month}월)` }, [
    h("div", { class: "ah-head" }, [
      h("h2", {}, [icon("calendar", 16), h("span", { text: "앞으로 12개월 일정" })]),
      h("a", { href: `#calendar-${now.slice(0, 4)}`, text: "일정 모두 보기" }),
    ]),
    timeLine(shown, span, now, open, { plain: "입법, 예정", most: LABELS }),
  ]);
}
