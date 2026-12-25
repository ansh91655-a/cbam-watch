// 달력 꼴로 놓는 두 묶음: 월간 동향(호마다 한 칸)과, 지난 설명회·교육(달마다 연 것).
import { byHeld, byMonth } from "../../toolkit/issues.js";
import { toolName } from "../../toolkit/entry.js";
import { h, safeLink } from "../../ui/dom.js";
import { day } from "../../ui/format.js";

function issue(cell, newest) {
  if (!cell) return h("li", { class: "issue-none", "aria-hidden": "true" });
  const { month, number, item } = cell;
  const link = safeLink(item.link, "", { "aria-label": `${item.name || item.title}(새 창)`, "data-new": newest ? "" : null }) || h("span", {});
  link.append(h("b", { text: `${month}월` }), h("span", { text: newest ? "최신호" : `${number}호` }));
  return h("li", {}, link);
}

// rows: 새것부터 놓인 자료. few가 있으면 가까운 몇 해만 놓는다
export function issueGrid(rows, few = 0) {
  const { years, others } = byMonth(rows);
  const newest = rows[0];
  return h("div", { class: "issues" }, [
    ...(few ? years.slice(0, few) : years).map(({ year, months }) => h("div", { class: "issue-year" }, [
      h("h3", { text: `${year}년` }),
      h("ol", {}, months.map((cell) => issue(cell, Boolean(cell) && cell.item === newest))),
    ])),
    others.length && !few ? h("ul", { class: "issue-others" }, others.map((item) => h("li", {}, toolName(item)))) : null,
  ]);
}

const what = (item) => (/설명회/.test(item.title) ? "설명회" : "교육");

// 한 해의 설명회와 교육: 달마다 연 것을 이름표로. 누르면 안내의 원문으로 간다
export function heldYear(items, year) {
  const months = byHeld(items, year);
  if (!months.some((rows) => rows.length)) return null;
  return h("div", { class: "held" }, [
    h("h3", { text: `${year}년 설명회·교육` }),
    h("ol", {}, months.map((rows, at) => h("li", { class: rows.length ? null : "held-none" }, [
      h("b", { text: `${at + 1}월` }),
      ...rows.map((item) => {
        const link = safeLink(item.link, what(item), { "aria-label": `${item.title}(${day(item.until || item.published)}, 새 창)`, title: item.title, "data-what": what(item) });
        return link;
      }),
    ]))),
    h("p", { class: "held-note", text: "개최일이 확인된 것은 그 달에, 그 밖의 것은 안내가 게시된 달에 표시했습니다." }),
  ]);
}
