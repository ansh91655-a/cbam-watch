// 일정선. 한 기간(일정 화면은 달력상 한 해, 첫 화면은 이번 달부터 열두 달, 첫 신고 일정은 신고 전해부터 두 해. calendar/span.js)을 한 줄로 그리고, 일정을 날짜 자리에 점으로 찍는다.
// 이름표는 선 위에 단을 나눠 놓는다(놓는 셈은 calendar/lanes.js). 자리가 없는 일정은 점만 찍고, 점을 누르면 그 일정으로 간다.
import { fitLabels } from "../calendar/lanes.js";
import { yearSpan } from "../calendar/span.js";
import { isAhead, weight } from "../calendar/upcoming.js";
import { caveatMark, splitCaveat } from "./caveat.js";
import { fill, h, moreHint } from "./dom.js";
import { koreanDate } from "./format.js";

const LABEL = { label: 172, gap: 14, lanes: 5 };   // 이름표의 폭, 이름표 사이의 틈, 쌓을 수 있는 단
const LANE_GAP = 8;                                // 단과 단 사이

// 달력상 한 해의 일정선(일정 화면)
export function yearLine(events, year, todayIso, onPick) {
  return timeLine(events, yearSpan(year), todayIso, onPick, { hint: "이름이 표시되지 않은 일정은 아래 월별 일정에서 확인할 수 있습니다." });
}

// 이름표를 먼저 줄 차례. 자리가 모자라면 뒤의 것이 점으로만 남는다:
// 목표로 삼은 일정(goal) → 다가오는 기한 → 다가오는 시행·행사 → 다가오는 가격 게시와 자주 돌아오는 일정(minor) → 지난 기한 → 지난 시행·행사 → 지난 가격 게시.
// 다가오는 것은 가까운 날부터, 지난 것은 최근 것부터다. (첫 신고 기한 같은 날이 가격 게시나 분기마다의 일정에 밀려 이름 없이 남지 않게 한다.)
function byWeight(events, todayIso) {
  const tier = (event) => (event.goal ? -1 : event.minor || event.kind === "가격" ? 2 : event.kind === "기한" ? 0 : 1) + (isAhead(event, todayIso) ? 0 : 3);
  return [...events].sort((a, b) => tier(a) - tier(b)
    || (isAhead(a, todayIso) ? String(a.date).localeCompare(String(b.date)) : String(b.date).localeCompare(String(a.date))));
}

// 같은 날의 일정은 이름표 하나로 묶는다(가장 무거운 것의 이름을 적고 나머지는 "외 n건"으로): Map(날짜 → 무거운 것부터의 일정)
function groupByDay(events) {
  const days = new Map();
  for (const event of events) days.set(String(event.date), [...(days.get(String(event.date)) || []), event]);
  for (const [date, list] of days) days.set(date, list.sort((a, b) => weight(b) - weight(a)));
  return days;
}

// 달의 눈금. 해는 첫 달과 1월 아래에만 적는다(여러 해를 그려 칸이 좁을 때, 첫 달이 12월이면 다음 칸의 해와 붙으므로 적지 않는다).
function monthAxis(span) {
  const crowded = span.months.length > 12 && span.months[0].month === 12;
  return h("div", { class: "yl-months", "aria-hidden": "true", style: `--months:${span.months.length}` }, span.months.map((one, index) => h("span", {}, [
    h("b", { text: `${one.month}월` }), (index === 0 && !crowded) || one.month === 1 ? h("small", { text: `${one.year}년` }) : null,
  ])));
}

const dateText = (event) => (String(event.date).length === 7 ? `${koreanDate(event.date, false)} 중` : koreanDate(event.date, false));

// span: calendar/span.js의 기간. 고를 수 있는 것: plain(범례에서 기본 점(남색)이 뜻하는 일정의 종류), most(이름표를 그만큼까지만 단다),
// below(달의 눈금 아래에 붙여 함께 밀리게 할 것), hint(이름표가 다 달리지 않았을 때 아래에 적는 글).
export function timeLine(events, span, todayIso, onPick, { plain = "시행, 행사, 예정", most = Infinity, below = null, hint = "점을 선택하면 일정 상세로 이동합니다." } = {}) {
  const inSpan = span.holds(todayIso);
  const mine = events.filter((event) => span.holds(event.date));
  const days = groupByDay(mine);
  const leads = byWeight([...days.values()].map((list) => list[0]), todayIso);
  const labels = h("div", { class: "yl-labels" });
  const track = h("div", { class: "yl-track" }, h("div", { class: "yl-line" }));
  const root = h("div", { class: "yearline" }, [labels, track, monthAxis(span), below]);
  const note = h("p", { class: "yl-note", hidden: true, text: hint });
  const wrap = moreHint(h("div", { class: "yearline-wrap" }));  // 좁은 화면에서 옆으로 밀 때, 가려진 쪽 끝을 흐리게 한다
  let centered = false;

  // 좁은 화면에서는 한 해가 다 보이지 않아 옆으로 민다. 처음에 오늘이 가운데에 오게 밀어 둔다(한 번만).
  function centerToday() {
    if (centered || !inSpan) return;
    const over = wrap.scrollWidth - wrap.clientWidth;
    if (over <= 0) return;
    centered = true;
    wrap.scrollLeft = Math.max(0, Math.min(over, root.offsetLeft + span.at(todayIso) * root.clientWidth - wrap.clientWidth / 2));
  }

  if (inSpan) {
    const at = span.at(todayIso) * 100;
    track.append(h("div", { class: "yl-done", style: `width:${at}%` }), h("div", { class: "yl-today", style: `left:${at}%`, title: `오늘 ${koreanDate(todayIso, false)}` }));
  } else if (todayIso > span.last) {
    track.append(h("div", { class: "yl-done", style: "width:100%" }));
  }
  for (const event of mine) {
    track.append(h("button", {
      class: "yl-dot", type: "button", style: `left:${span.at(event.date) * 100}%`, "data-kind": event.kind || null, "data-month": String(event.date).length === 7 ? "true" : null,
      "data-past": isAhead(event, todayIso) ? null : "true", "data-goal": event.goal ? "true" : null, "aria-label": `${koreanDate(event.date)} ${event.title}`, title: `${dateText(event)} ${event.title}`, onclick: () => onPick(event),
    }));
  }

  function labelNode({ event, left, flipped }) {
    const { name, flag } = splitCaveat(event.title);  // 이름이 잘려도 '보도 기준' 같은 단서는 날짜 옆에 보인다
    const others = days.get(String(event.date)).length - 1;
    return h("button", { class: "yl-label", type: "button", "data-flipped": flipped ? "true" : null, "data-past": isAhead(event, todayIso) ? null : "true", "data-goal": event.goal ? "true" : null,
      style: `left:${left}px; width:${LABEL.label}px`, title: name, onclick: () => onPick(event) }, [
      h("span", { class: "d" }, [dateText(event), others ? h("span", { class: "yl-more", text: ` 외 ${others}건` }) : null, caveatMark(flag)]),
      h("span", { class: "t", text: name }),
    ]);
  }

  // 단의 높이는 그 단에서 가장 긴 이름표에 맞춘다(이름이 세 줄까지 온전히 보이게).
  function layout() {
    const width = root.clientWidth;
    if (!width) return;
    const placed = fitLabels(leads.map((event) => ({ event, center: span.at(event.date) * width })), { width, ...LABEL }, most);
    const nodes = placed.map(labelNode);
    fill(labels, nodes);
    const heights = Array.from({ length: Math.max(1, ...placed.map((one) => one.lane + 1)) }, () => 0);
    placed.forEach((one, index) => { heights[one.lane] = Math.max(heights[one.lane], nodes[index].offsetHeight + LANE_GAP); });
    const total = heights.reduce((sum, one) => sum + one, 0);
    labels.style.height = `${total}px`;
    const stems = placed.map((one, index) => {
      const top = total - heights.slice(0, one.lane + 1).reduce((sum, height) => sum + height, 0);
      nodes[index].style.top = `${top}px`;
      return h("div", { class: "yl-stem", style: `left:${one.center}px; top:${top}px; height:${total - top + 10}px` });
    });
    labels.prepend(...stems);
    note.hidden = placed.length === leads.length;
    centerToday();
  }

  new ResizeObserver(layout).observe(root);
  const key = (kind, text) => h("span", {}, [h("i", { class: "yl-dot", "data-kind": kind }), text]);
  const legend = h("div", { class: "yl-legend", "aria-hidden": "true" }, [
    key(null, plain), key("기한", "기한"), mine.some((event) => event.kind === "가격") ? key("가격", "가격 게시") : null,
    mine.some((event) => String(event.date).length === 7) ? h("span", {}, [h("i", { class: "yl-dot", "data-month": "true" }), "월 단위 일정"]) : null,
    inSpan ? h("span", {}, [h("i", { class: "yl-key-today" }), `오늘 ${koreanDate(todayIso, false)}`]) : null,
  ]);
  // 옆으로 미는 것은 일정선뿐이다. 범례와 안내 글은 밀리지 않게 그 밖에 둔다.
  wrap.append(root);
  return h("div", { class: "yearline-card" }, [wrap, h("div", { class: "yl-foot" }, [legend, note])]);
}
