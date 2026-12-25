// 자료 묶음 하나: 왼쪽에 사진과 이름, 설명, 건수, 오른쪽에 그 묶음의 자료. 월간 동향과 설명회는 달력 꼴로 놓는다(months.js).
import { byOrigin, lately, TOOLKIT } from "../../toolkit/shelf.js";
import { pastRow } from "../../toolkit/entry.js";
import { PICTURES } from "../../toolkit/pictures.js";
import { tiles } from "../../toolkit/tile.js";
import { h } from "../../ui/dom.js";
import { today } from "../../ui/format.js";
import { icon } from "../../ui/icons.js";
import { cardPhoto } from "../../ui/photo.js";
import { heldYear, issueGrid } from "./months.js";

const PREVIEW = 4;   // 전체를 볼 때 묶음마다 보여 주는 자료의 수
const PLACE = { "국내": "국내 기관", "EU": "EU 집행위원회", "영국": "영국 정부" };
const PAST = { support: "지난 공고", training: "지난 설명회·교육" };
const NONE = { support: "올해 새로 게시된 지원사업 공고가 없습니다.", training: "예정된 설명회·교육 공지가 없습니다. 지난 설명회의 내용은 발표자료에서 확인할 수 있습니다." };

const LASTYEAR = " 아래는 지난해의 공고이며, 모집 여부는 원문에서 확인해 주세요.";

const none = (code, more = "") => h("p", { class: "tool-none", text: (NONE[code] || "현재 자료가 없습니다.") + more });
// 지금 쓸 수 있는 자료가 없을 때: 없다는 안내와, 있으면 지난해의 공고
const instead = (code, last) => [none(code, last.length ? LASTYEAR : ""), last.length ? tiles(last) : null];
const items = (rows) => rows.map((row) => row.item);

function held(shelf, whole) {
  const year = Number(today().slice(0, 4));
  const all = items([...shelf.now, ...shelf.past]);
  const found = [year, year - 1].map((one) => heldYear(all, one)).filter(Boolean);
  return whole ? found : found.slice(0, 1);   // 전체 화면에는 가장 가까운 한 해만(새해 첫머리에는 지난해가 보인다)
}

// 전체 화면에서 그 묶음을 대신해 보여 줄 것
function preview(shelf) {
  if (shelf.use.code === "monthly") return [issueGrid(items([...shelf.now, ...shelf.past]), 2)];
  const rows = shelf.now.length ? [tiles(shelf.now.slice(0, PREVIEW))] : instead(shelf.use.code, lately(shelf, today()).slice(0, PREVIEW));
  return shelf.use.code === "training" ? [...rows, ...held(shelf, false)] : rows;
}

export function shelfRow(shelf) {
  const { use, size } = shelf;
  const href = `#${TOOLKIT}-${use.code}`;
  return h("section", { class: "shelf", "aria-labelledby": `h-tool-${use.code}` }, [
    h("div", { class: "shelf-head" }, [
      cardPhoto(PICTURES[use.code], "shelf-photo"),
      h("h2", { id: `h-tool-${use.code}`, text: use.name }),
      h("p", { text: use.about }),
      h("a", { class: "shelf-all", href, "aria-label": `${use.name} ${size}건 모두 보기` }, [h("span", { text: `${size}건 모두 보기` }), icon("next", 15)]),
    ]),
    h("div", { class: "shelf-body" }, preview(shelf)),
  ]);
}

// 한 묶음을 다 볼 때에는 자료를 낸 곳(국내, EU, 영국)으로 나눈다
function parted(rows) {
  const parts = byOrigin(rows);
  if (parts.length < 2) return [tiles(rows)];
  return parts.map(({ origin, rows: mine }) => h("section", { class: "stack", "aria-label": PLACE[origin] || origin }, [
    h("h3", { class: "tool-origin" }, [h("span", { text: PLACE[origin] || origin }), h("span", { class: "count", text: `${mine.length}건` })]), tiles(mine)]));
}

export function shelfPage(shelf) {
  const { use, now } = shelf;
  const last = lately(shelf, today());
  const past = shelf.past.filter((row) => !last.some((one) => one.item === row.item));
  if (use.code === "monthly") return [issueGrid(items([...now, ...past]))];
  return [
    ...(now.length ? parted(now) : instead(use.code, last)),
    ...(use.code === "training" ? held(shelf, true) : []),
    past.length ? h("details", { class: "tool-past", open: now.length || last.length || use.code === "training" ? null : true }, [
      h("summary", { text: `${last.length ? "그 밖의 " : ""}${PAST[use.code] || "이전 판과 지난 자료"} ${past.length}건` }), h("ul", {}, past.map(pastRow))]) : null,
  ];
}
