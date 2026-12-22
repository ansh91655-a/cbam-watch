// 기업 활용 자료. 국내 기업이 바로 쓸 수 있는 지원사업, 교육, 매뉴얼, 서식을 묶음마다 모아 보여 준다.
// 맨 위에 상담 창구를 두고, 왼쪽에서 묶음을 고른다. 마감된 공고와 이전 판은 접어 둔다. 주소의 값(#toolkit-manual)은 묶음의 코드다.
import * as data from "../data.js";
import { contactList } from "../toolkit/contacts.js";
import { pastRow, toolRow } from "../toolkit/entry.js";
import { byOrigin, ICONS, shelves, TOOLKIT } from "../toolkit/shelf.js";
import { band } from "../ui/band.js";
import { empty, fill, h } from "../ui/dom.js";
import { today } from "../ui/format.js";
import { icon } from "../ui/icons.js";
import { groupTabs } from "../ui/tabs.js";

const PREVIEW = 4;   // 전체를 볼 때 묶음마다 보여 주는 자료의 수
const LEAD = "국내 기업의 CBAM 실무에 필요한 지원사업, 교육, 매뉴얼, 서식을 모았습니다. 국내외 공공기관이 무료로 공개한 자료입니다.";
const PLACE = { "국내": "국내 기관", "EU": "EU 집행위원회", "영국": "영국 정부" };
const PAST = { support: "마감된 공고", training: "지난 설명회·교육" };
const NONE = { support: "올해 새로 게시된 지원사업 공고가 없습니다.", training: "예정된 설명회·교육 공지가 없습니다. 지난 설명회의 내용은 발표자료에서 확인할 수 있습니다." };

const listOf = (rows) => h("ul", { class: "tools" }, rows.map(toolRow));

// 한 묶음을 다 볼 때에는 자료를 낸 곳(국내, EU, 영국)으로 나눈다
function parted(rows) {
  const parts = byOrigin(rows);
  if (parts.length < 2) return listOf(rows);
  return h("div", { class: "stack" }, parts.flatMap(({ origin, rows: mine }) => [h("h3", { class: "tool-origin", text: PLACE[origin] || origin }), listOf(mine)]));
}

function section({ use, now, past }, whole) {
  const shown = whole ? now : now.slice(0, PREVIEW);
  const total = now.length + past.length;
  const all = whole ? h("span", { class: "count", text: `${total}건` })
    : h("a", { href: `#${TOOLKIT}-${use.code}`, "aria-label": `${use.name} ${total}건 모두 보기`, text: `${total}건 모두 보기` });
  return h("section", { class: "topic-sec tool-sec", "aria-labelledby": `h-tool-${use.code}` }, [
    h("div", { class: "sec-head" }, [h("h2", { id: `h-tool-${use.code}` }, [h("span", { class: "chipicon" }, icon(ICONS[use.code] || "file", 22)), h("span", { text: use.name })]), all]),
    h("p", { class: "about", text: use.about }),
    shown.length ? (whole ? parted(shown) : listOf(shown)) : h("p", { class: "tool-none", text: NONE[use.code] || "현재 자료가 없습니다." }),
    whole && past.length ? h("details", { class: "tool-past", open: now.length ? null : true }, [
      h("summary", { text: `${PAST[use.code] || "이전 판과 지난 자료"} ${past.length}건` }), h("ul", {}, past.map(pastRow))]) : null,
  ]);
}

export async function render(main, arg) {
  const [items, book] = await Promise.all([data.items(), data.toolkit()]);
  const list = shelves(items, book.uses, today());
  const picked = list.find((shelf) => shelf.use.code === arg) || null;
  const count = (shelf) => shelf.now.length + shelf.past.length;
  const line = (href, name, picture, size, current) => h("a", { href, "aria-current": current ? "true" : null },
    [h("span", { class: "chipicon" }, icon(picture, 17)), h("span", { text: name }), h("span", { class: "n", text: size })]);
  const side = h("nav", { class: "side-nav", "aria-label": "자료 종류" }, [
    line(`#${TOOLKIT}`, "전체", "toolkit", list.reduce((sum, shelf) => sum + count(shelf), 0), !picked),
    ...list.map((shelf) => line(`#${TOOLKIT}-${shelf.use.code}`, shelf.use.name, ICONS[shelf.use.code] || "file", count(shelf), shelf === picked)),
  ]);
  fill(main,
    band(picked ? `기업 활용 자료: ${picked.use.name}` : "기업 활용 자료", picked ? `${picked.use.about}입니다.` : LEAD, groupTabs("toolkit"), TOOLKIT),
    contactList(picked && picked.use.code !== "support" ? [] : book.contacts),
    h("div", { class: "with-side" }, [h("aside", { class: "side" }, side),
      h("div", { class: "stack-l" }, list.length ? (picked ? [picked] : list).map((shelf) => section(shelf, Boolean(picked))) : empty("게시된 자료가 없습니다."))]),
  );
  return picked ? picked.use.name : "";
}
