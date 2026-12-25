// 규제. 규제마다 지금 어느 단계에 있는지, 그동안 무슨 일이 있었는지, 다음에 무엇이 남았는지를 보여 준다.
// #rules는 전체 화면, #rules-<묶음>은 한 묶음, #rules-<규제>는 한 규제의 자세한 화면(rules/detail.js)이다.
// #rules-recent(와 #rules-recent-90)는 연혁을 합쳐 최근에 달라진 것만 보는 화면이다(rules/recent.js).
// 전체 화면은 구성도(rules/map.js)로 규제 전부의 자리와 단계를 먼저 보이고, 진행 중인 규제의 단계별 날짜(rules/phases.js)와 시행 중인 규정의 날짜(rules/dates.js)를 표로 잇는다.
import * as data from "../data.js";
import { readRule } from "../laws/refs.js";
import { changes, periodOf, RECENT, sidePeriod } from "../rules/changes.js";
import { band } from "../ui/band.js";
import { empty, fill, h } from "../ui/dom.js";
import { koreanDate, today } from "../ui/format.js";
import { groupTabs } from "../ui/tabs.js";
import { dateBlock } from "./rules/dates.js";
import { detail } from "./rules/detail.js";
import { figure } from "./rules/figure.js";
import { groupSection } from "./rules/group.js";
import { mapBlock, shortNames } from "./rules/map.js";
import { phaseBlock } from "./rules/phases.js";
import { picker } from "./rules/picker.js";
import { recentBlock, recentPage } from "./rules/recent.js";

// 머리 띠의 사진: 영국의 규제에 EU 의회의 사진이 놓이지 않게 가른다
const picture = (group) => (group === "uk" ? "hb-uk" : "rules");

const note = () => h("p", { class: "rule-note" }, [
  h("span", { text: "연혁에는 항목별로 원문 링크를 제공합니다. 공식 발표 없이 언론 보도로만 확인된 내용은 '언론 보도'로 표시했습니다. 정확한 내용은 원문에서 확인해 주세요. " }),
  h("a", { href: "#procedure", text: "단계의 의미와 기관의 역할은 입법 절차에서 확인할 수 있습니다." }),
]);

export async function render(main, arg) {
  const [body, items, book] = await Promise.all([data.regulations(), data.items(), data.procedures()]);
  const rules = body.regulations || [];
  const groups = (body.groups || []).filter((group) => rules.some((rule) => rule.group === group.code));
  if (!rules.length) {
    fill(main, band("규제", "규제별 현재 단계를 정리했습니다.", groupTabs("rules")), empty("규제 자료를 불러오지 못했습니다. 잠시 후 다시 시도해 주세요."));
    return "";
  }
  const one = rules.find((rule) => rule.id === arg);
  if (one) {
    const [drawing, acts, refs] = [await figure(one), await data.laws(), await data.refs()];
    detail(main, one, { group: groups.find((group) => group.code === one.group) || { code: "", name: "" }, items, drawing, acts, read: readRule(refs, one.id), book, picture: picture(one.group) });
    return "";
  }
  const days = periodOf(arg);
  const sideDays = sidePeriod(arg);                          // '최근 변경 사항'이 가리키는 날수(변화 기록을 보고 있으면 보고 있는 날수)
  const recent = changes(rules, today(), sideDays).length;   // 거기에 적는 건수
  if (days) {
    fill(main,
      band("규제: 최근 변경 사항", `규제 ${rules.length}건의 연혁 중 최근 ${days}일의 변경 사항을 날짜순으로 정리했습니다.`, groupTabs("rules"), "rules"),
      picker(rules, groups, RECENT, recent, sideDays), h("div", { class: "stack-l" }, recentPage(rules, days)));
    return "규제: 최근 변경 사항";
  }
  const picked = groups.find((group) => group.code === arg);
  if (picked) {
    fill(main, band(`규제: ${picked.name}`, picked.about, groupTabs("rules"), picture(picked.code)),
      picker(rules, groups, picked.code, recent, sideDays), groupSection(picked, rules.filter((rule) => rule.group === picked.code), book), note());
    return "";
  }
  fill(main, band("규제", `규제별 현재 단계와 다음 절차를 정리했습니다. ${koreanDate(body.asOf)} 기준입니다.`, groupTabs("rules"), picture("")),
    picker(rules, groups, "", recent, sideDays), mapBlock(rules, body.map), phaseBlock(rules, book, shortNames(body.map)), dateBlock(rules), recentBlock(rules), note());
  return "";
}
