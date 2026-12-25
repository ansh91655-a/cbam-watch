// 규제 화면들이 함께 쓰는 작은 조각: 현재 단계의 표시와 다음 단계의 줄. 모양은 css/rules.css에 있다.
import { toneOf } from "../../rules/stages.js";
import { h, safeLink, unsplit } from "../../ui/dom.js";
import { countdown, keepWhole, koreanDate } from "../../ui/format.js";

// 규제의 이름: 가운뎃점으로 이은 말과 사건 번호(C-512/23)가 줄 끝에서 갈라지지 않게 묶은 자식들. 글자는 바꾸지 않는다.
export function ruleName(rule) {
  return unsplit(rule.name).flatMap((part) => (typeof part === "string"
    ? part.split(/([A-Z]-\d+\/\d+)/).map((one, index) => (index % 2 ? h("span", { class: "nb", text: one }) : one))
    : part));
}

// 현재 단계: 점과 글. 바탕을 칠하지 않아 목록에 여럿 놓여도 규제명보다 앞서 보이지 않는다.
export function stageMark(rule) {
  return h("span", { class: "stage-mark", "data-tone": toneOf(rule), text: rule.stage });
}

// 다음 일정의 날과 남은 날수. 그 날이 지났으면 지난 날수가 나온다(자료를 고치기 전까지 날짜를 감추거나 '미정'으로 적지 않는다).
export const nextDay = (rule) => h("time", { datetime: rule.nextDate, text: `${koreanDate(rule.nextDate)}, ${countdown(rule.nextDate)}` });

// 다음 단계. 날짜가 있으면 그 날짜와, 그 날짜를 알려 준 출처(자료에 적혀 있을 때)를 함께 보여 준다.
export function nextLine(rule) {
  if (!rule.next) return null;
  const when = rule.nextDate ? nextDay(rule) : null;
  const from = rule.nextDate && rule.nextSource ? safeLink(rule.nextSource.url, rule.nextSource.text) : null;
  return h("p", { class: "rule-next" }, [h("strong", { text: "다음 단계" }), when, h("span", { text: rule.next }),
    from ? h("span", { class: "rule-next-from ref-links" }, [h("span", { text: "날짜 출처 " }), from]) : null]);
}

// 규제의 연혁에서 가장 나중 일의 날짜(없으면 빈 글)
export function lastDate(rule) {
  const last = rule.timeline[rule.timeline.length - 1];
  return last ? last.date : "";
}

// 문서 번호. 번호 하나가 두 줄로 갈라지지 않고, 번호를 잇는 가운뎃점이 줄의 처음에 오지 않게 한다(글자는 그대로다).
export const documentNumber = (rule) => keepWhole(rule.official).replace(/ · /g, "\u00a0· ");

// 규제를 한 줄로 푼 말(data/glance.json). 적혀 있지 않은 규제면 null
export const gistOf = (rule) => (rule.glance && rule.glance.gist ? h("p", { class: "gist" }, unsplit(rule.glance.gist)) : null);
