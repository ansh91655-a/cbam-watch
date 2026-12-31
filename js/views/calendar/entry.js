// 일정 목록의 한 날: 왼쪽에 날짜와 남은 날 수, 오른쪽에 그날의 일정을 차례로 놓는다. 같은 날의 일정을 모아 날짜를 되풀이해 적지 않는다.
// 의무 일정에는 대상, 근거를 함께 적고, 생산자와 검증기관이 볼 것과 국문 번역은 접어 둔다. 그 역할을 골라 보는 동안에는 그 역할이 볼 것을 펼쳐 적는다.
import { repeatName } from "../../calendar/repeat.js";
import { isAhead } from "../../calendar/upcoming.js";
import { h, safeLink } from "../../ui/dom.js";
import { countdown, koreanDate } from "../../ui/format.js";
import { lawRefs } from "../../ui/lawrefs.js";
import { eventId } from "../../ui/monthgrid.js";
import { outMark } from "../../ui/outmark.js";

const KINDS = { "가격": "가격 게시" };

// 출처. 같은 일정을 적은 출처가 여럿이면 모두 적는다(tools/publish/event_merge.py가 한 일정으로 묶는다).
function sources(event) {
  const all = [{ link: event.link, sourceName: event.sourceName }, ...(event.also || [])];
  return h("p", { class: "ag-src" }, [h("span", { class: "ag-key", text: event.duty ? "근거" : "출처" }), h("span", {}, all.flatMap((one, index) => {
    const link = safeLink(one.link, one.sourceName || "원문");
    if (link) link.append(outMark());
    return [index ? h("span", { text: ", " }) : null, link || h("span", { text: one.sourceName || "" })];
  }))]);
}

const aside = (name, text) => (text ? h("p", { class: "ag-aside" }, [h("b", { text: name }), h("span", { text })]) : null);

// 역할마다 따로 적어 둔 글: 역할의 이름(duties.json의 roles) → 화면에 적는 이름과 그 글이 든 칸
const NOTES = [
  { role: "operator", name: "생산자 준비 사항", key: "supplier" },
  { role: "verifier", name: "검증기관 참고 사항", key: "verifier" },
];

// 접어 두는 것: 고른 역할의 것이 아닌 글과 근거 조문의 국문 번역. 이름 줄에는 들어 있는 것만 적는다.
function more(duty, refs, role) {
  if (!duty) return null;
  const notes = NOTES.filter((one) => one.role !== role && duty[one.key]);
  const inside = [...notes.map((one) => one.name), ...(refs && refs.length ? ["국문 번역"] : [])];
  if (!inside.length) return null;
  return h("details", { class: "ag-more" }, [
    h("summary", { "aria-label": `${duty.title}: ${inside.join(", ")}`, text: inside.join(", ") }),
    h("div", { class: "ag-more-body" }, [...notes.map((one) => aside(one.name, duty[one.key])), lawRefs(refs, "국문 번역")]),
  ]);
}

function entry(event, refs, role) {
  const { duty } = event;
  const own = duty ? NOTES.find((one) => one.role === role && duty[one.key]) : null;
  const repeat = duty ? repeatName(duty) : "";
  return h("article", { class: "ag-item", id: eventId(event), tabindex: "-1" }, [
    h("h4", { id: duty ? `duty-${duty.id}` : null, text: event.title }),
    h("p", { class: "ag-meta" }, [
      h("span", { class: "ag-kind", "data-kind": event.kind || null, text: KINDS[event.kind] || event.kind || "일정" }),
      event.scheme || duty ? h("span", { text: event.scheme || duty.schemeName }) : null,
      repeat ? h("span", { text: repeat }) : null,
      duty ? h("span", { text: `대상: ${duty.who}` }) : null,
    ]),
    event.text ? h("p", { class: "ag-text", text: event.text }) : null,
    event.basis ? h("p", { class: "ag-text ag-quote", lang: "en", text: `“${event.basis}”` }) : null,
    own ? aside(own.name, duty[own.key]) : null,
    h("div", { class: "ag-foot" }, [sources(event), more(duty, refs, role)]),
  ]);
}

// date는 "2027-01-04"나 "2026-12"(원문에 달까지만 적힌 일정). refs는 { 의무 id: 근거 조문 }, role은 고른 역할(없으면 빈 글). 해는 달의 이름에 적혀 있으므로 날짜에는 적지 않는다.
export function dayRow(date, events, { todayIso, refs, role }) {
  const whole = date.length === 10;
  const [name, weekday] = whole ? koreanDate(date, false).replace(")", "").split("(") : [`${Number(date.slice(5, 7))}월 중`, ""];
  const ahead = isAhead(events[0], todayIso);
  return h("li", { class: "ag-day", "data-past": ahead ? null : "true", "data-due": events.some((one) => one.kind === "기한") ? "true" : null }, [
    h("p", { class: "ag-when" }, [
      h("time", { datetime: date }, [h("b", { text: name }), weekday ? h("span", { text: `(${weekday})` }) : null]),
      whole ? (ahead ? h("span", { class: "ag-left", text: countdown(date) }) : null) : h("span", { class: "ag-undated", text: "원문에 일자 없음" }),
    ]),
    h("div", { class: "ag-items" }, events.map((event) => entry(event, event.duty ? refs[event.duty.id] : null, role))),
  ]);
}
