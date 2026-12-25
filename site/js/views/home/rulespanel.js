// 첫 화면의 '규제 진행 상황': 아직 끝나지 않은 규제를, 다음 일정이 가까운 것부터 그다음은 최근에 달라진 것부터 몇 건 표에 놓는다(rules/latest.js).
import { byInterest, latest } from "../../rules/latest.js";
import { toneOf } from "../../rules/stages.js";
import { h, table, unsplit } from "../../ui/dom.js";
import { koreanDate, today } from "../../ui/format.js";
import { stackable } from "../../ui/stack.js";
import { track } from "../../ui/track.js";
import { section } from "./section.js";

const ROWS = 5;
const OPEN_TONES = ["progress", "planned", "dispute"];
const HEAD = ["규제", "현재 단계", "날짜", "내용"];   // 날짜 칸에는 그 날짜가 다음 일정인지 최근 변경인지를 함께 적는다

function row(rule, now) {
  const last = latest(rule, now);
  return h("tr", {}, [
    h("td", {}, h("a", { href: `#rules-${rule.id}` }, unsplit(rule.name))),
    h("td", { "data-tone": toneOf(rule) }, [rule.path && rule.path.length ? track(rule.path, rule.at) : null, h("span", { class: "hr-stage", text: rule.stage })]),
    h("td", { class: "cell-line" }, last ? [h("span", { class: "hr-kind", text: `${last.label} ` }), h("time", { datetime: last.date, text: koreanDate(last.date) })] : []),
    h("td", { text: last ? last.text : "" }),
  ]);
}

export function rulesPanel(body) {
  const all = body.regulations || [];
  const now = today();
  const open = byInterest(all.filter((rule) => OPEN_TONES.includes(rule.tone)), now).slice(0, ROWS);
  if (!open.length) return null;
  const sheet = stackable(table(HEAD, open.map((rule) => row(rule, now)), "규제 진행 상황"), { wideLast: true });
  sheet.classList.add("home-rules");
  return section("rules", { id: "h-rules", title: "규제 진행 상황", href: "#rules", more: `규제 ${all.length}건 모두 보기`, tone: "grey" }, [sheet]);
}
