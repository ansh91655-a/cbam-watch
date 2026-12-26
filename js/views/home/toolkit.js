// 첫 화면의 '기업 활용 자료': 지원사업, 매뉴얼, 서식, 발표자료와 월간 동향에서 지금 쓸 수 있는 것을 사진이 있는 네 칸으로 보여 주고, 헬프데스크 전화를 함께 둔다.
import { phoneLink } from "../../toolkit/contacts.js";
import { toolName } from "../../toolkit/entry.js";
import { PICTURES } from "../../toolkit/pictures.js";
import { shelves, TOOLKIT } from "../../toolkit/shelf.js";
import { h } from "../../ui/dom.js";
import { day, today } from "../../ui/format.js";
import { icon } from "../../ui/icons.js";
import { cardPhoto } from "../../ui/photo.js";
import { section } from "./section.js";

const COLUMNS = ["support", "manual", "form", "slides"];
const ROWS = 3;

function column(shelf) {
  return h("section", { class: "tk-col", "aria-labelledby": `h-tk-${shelf.use.code}` }, [
    h("h3", { id: `h-tk-${shelf.use.code}` }, h("a", { href: `#${TOOLKIT}-${shelf.use.code}` }, [cardPhoto(PICTURES[shelf.use.code]), h("span", { text: shelf.use.name }), icon("next", 18)])),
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
  return section("toolkit", { id: "h-toolkit", title: "기업 활용 자료", href: `#${TOOLKIT}`, more: `자료 ${total}건 모두 보기` }, [
    h("div", { class: "tk-cols", "data-n": shown.length }, shown.map(column)),
    desk ? h("p", { class: "tk-desk" }, [h("span", { class: "tk-name" }, [h("b", { text: desk.name }), h("span", { text: desk.about })]), phoneLink(desk.phone)]) : null,
  ]);
}
