// 규제 화면 위의 고르는 줄: 전체, 묶음들, 그리고 '최근 변경 사항'(연혁을 합쳐 최근에 달라진 것만 보는 화면).
import { hrefOf, RECENT } from "../../rules/changes.js";
import { h } from "../../ui/dom.js";

const chip = (href, on, name, size) => h("a", { class: "chip", href, "aria-current": on ? "true" : null }, [h("span", { text: name }), h("span", { class: "n", text: size })]);

// picked: 고른 묶음의 이름, 전체면 "", 최근 변화면 RECENT. recent: 최근 변화의 건수, days: 그 건수를 센 날수
// (변화 기록을 보고 있으면 보고 있는 날수, 다른 화면이면 기본 날수: rules/changes.js의 sidePeriod). 주소도 그 날수의 것으로 적는다.
export function picker(rules, groups, picked, recent, days) {
  return h("nav", { class: "chips slide-chips", "aria-label": "규제 분류" }, [
    chip("#rules", !picked, "전체", rules.length),
    ...groups.map((group) => chip(`#rules-${group.code}`, picked === group.code, group.name, rules.filter((rule) => rule.group === group.code).length)),
    chip(hrefOf(days), picked === RECENT, "최근 변경 사항", recent),
  ]);
}
