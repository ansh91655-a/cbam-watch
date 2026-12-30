// 기업 활용 자료. 국내 기업이 바로 쓸 수 있는 지원사업, 교육, 매뉴얼, 서식을 모아 보여 준다.
// 전체 화면은 상담 창구, 업무 순서로 찾기, 묶음마다의 새 자료를 차례로 놓는다. 묶음 하나의 화면(#toolkit-manual)에는 그 묶음의 자료를 모두 놓고 지난 것은 접어 둔다.
import * as data from "../data.js";
import { contactDesk } from "../toolkit/contacts.js";
import { pathBlock } from "../toolkit/path.js";
import { shelves, TOOLKIT } from "../toolkit/shelf.js";
import { band } from "../ui/band.js";
import { empty, fill, h } from "../ui/dom.js";
import { today } from "../ui/format.js";
import { groupTabs } from "../ui/tabs.js";
import { unloaded } from "../ui/unloaded.js";
import { shelfPage, shelfRow } from "./toolkit/section.js";

const LEAD = "국내 기업의 CBAM 실무에 필요한 지원사업, 교육, 매뉴얼, 서식을 모았습니다. 국내외 공공기관이 무료로 공개한 자료입니다.";

// 묶음을 고르는 줄. 전체 화면에서는 자료 목록의 머리에, 묶음의 화면에서는 맨 위에 놓는다
function picker(list, picked) {
  const chip = (href, name, size, current) => h("a", { class: "chip", href, "aria-current": current ? "true" : null }, [h("span", { text: name }), h("span", { class: "n", text: size })]);
  return h("nav", { class: "chips tool-chips", "aria-label": "자료 종류" }, [
    chip(`#${TOOLKIT}`, "전체", list.reduce((sum, shelf) => sum + shelf.size, 0), !picked),
    ...list.map((shelf) => chip(`#${TOOLKIT}-${shelf.use.code}`, shelf.use.name, shelf.size, shelf === picked)),
  ]);
}

export async function render(main, arg) {
  const [items, book] = await Promise.all([data.items(), data.toolkit()]);
  const list = shelves(items, book.uses, today());
  const picked = list.find((shelf) => shelf.use.code === arg) || null;
  const head = band(picked ? `기업 활용 자료: ${picked.use.name}` : "기업 활용 자료", picked ? `${picked.use.about}입니다.` : LEAD, groupTabs("toolkit"), TOOLKIT);
  if (data.missed("items") || data.missed("toolkit")) {
    fill(main, head, unloaded("자료를"));
    return "";
  }
  if (picked) {
    fill(main, head, picker(list, picked), picked.use.code === "support" ? contactDesk(book.contacts) : null, h("h2", { class: "sr", text: picked.use.name }), h("div", { class: "stack-l tool-page" }, shelfPage(picked)));
    return picked.use.name;
  }
  fill(main, head,
    contactDesk(book.contacts),
    pathBlock(book.path, items, today()),
    h("section", { class: "stack", "aria-labelledby": "h-kinds" }, [
      h("div", { class: "sec-head" }, h("h2", { id: "h-kinds", text: "종류별 자료" })),
      picker(list, null),
      list.length ? h("div", { class: "shelves" }, list.map(shelfRow)) : empty("게시된 자료가 없습니다."),
    ]),
  );
  return "";
}
