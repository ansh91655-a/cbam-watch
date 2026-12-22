// 첫 화면의 '기업 활용 자료': 지원사업, 매뉴얼, 서식, 발표자료와 월간 동향에서 지금 쓸 수 있는 것을 네 칸으로 보여 주고, 헬프데스크 전화를 함께 둔다.
import { phoneLink } from "../../toolkit/contacts.js";
import { toolName } from "../../toolkit/entry.js";
import { ICONS, shelves, TOOLKIT } from "../../toolkit/shelf.js";
import { h } from "../../ui/dom.js";
import { day, today } from "../../ui/format.js";
import { icon } from "../../ui/icons.js";

const COLUMNS = ["support", "manual", "form", "slides"];
const ROWS = 3;

function column(shelf) {
  return h("section", { class: "tk-col", "aria-labelledby": `h-tk-${shelf.use.code}` }, [
    h("h3", { id: `h-tk-${shelf.use.code}` }, h("a", { href: `#${TOOLKIT}-${shelf.use.code}` }, [h("span", { class: "chipicon" }, icon(ICONS[shelf.use.code], 18)), h("span", { text: shelf.use.name }), icon("next", 15)])),
    h("ul", {}, shelf.now.slice(0, ROWS).map(({ item, label }) => h("li", {}, [
      toolName(item),
      h("span", { class: "tk-when" }, [label ? h("b", { text: label }) : null, h("span", { text: day(item.published) })]),
    ]))),
  ]);
}

export function toolkitPanel(items, book) {
  const all = shelves(items, book.uses, today());
  const shown = COLUMNS.map((code) => all.find((shelf) => shelf.use.code === code)).filter((shelf) => shelf && shelf.now.length);
  if (!shown.length) return null;
  const desk = book.contacts.find((row) => row.phone);
  const total = all.reduce((sum, shelf) => sum + shelf.size, 0);
  return h("section", { class: "toolkit", "aria-labelledby": "h-toolkit" }, [
    h("div", { class: "sec-head" }, [h("h2", { id: "h-toolkit", text: "기업 활용 자료" }), h("a", { href: `#${TOOLKIT}`, text: `${total}건 모두 보기` })]),
    h("div", { class: "tk-cols", "data-n": shown.length }, shown.map(column)),
    desk ? h("p", { class: "tk-desk" }, [h("span", { text: desk.name }), phoneLink(desk.phone), h("span", { class: "tk-note", text: desk.about })]) : null,
  ]);
}
