// 첫 화면. 맨 위에 큰 머리(제목, 실제 사진, 지금 가격, 앞으로 12개월 일정)를 두고, 바로 아래에 처음 온 사람을 위한 길잡이와 가장 최근의 요약을 놓는다.
// 이어서 국내 기업이 바로 쓸 수 있는 자료(기업 활용 자료), 가장 중요한 소식, 다가오는 일정, 가격 추세, 주제별 소식을 칸으로 나눠 놓고, 규제 진행 상황, 품목 코드 조회, 최근 소식을 차례로 두며,
// 맨 아래 짙은 띠에 부문별 보기로 가는 칸을 둔다. 칸마다의 모듈은 home/ 아래에 있다.
import * as data from "../data.js";
import { isHigh } from "../news/importance.js";
import { leadFirst } from "../news/lead.js";
import { photosFor } from "../news/photo.js";
import { isAside } from "../toolkit/shelf.js";
import { newsList } from "../ui/card.js";
import { empty, fill, h } from "../ui/dom.js";
import { daysSince, today } from "../ui/format.js";
import { digestPanel, latestDigest } from "./home/digest.js";
import { feature } from "./home/feature.js";
import { hero } from "./home/hero.js";
import { lookupBar } from "./home/lookup.js";
import { pricePanel } from "./home/pricepanel.js";
import { rulesPanel } from "./home/rulespanel.js";
import { schedule } from "./home/schedule.js";
import { sectors } from "./home/sectors.js";
import { startGuide } from "./home/start.js";
import { toolkitPanel } from "./home/toolkit.js";
import { topicsPanel } from "./home/topics.js";

const IMPORTANT_DAYS = 45;
const RECENT_COUNT = 6;
const MORE_IMPORTANT = 3;

export async function render(main) {
  const [all, events, digests, book, rules, kit] = await Promise.all([data.items(), data.events(), data.digests(), data.prices(), data.regulations(), data.toolkit()]);
  // 처음에 한꺼번에 채운 소식 가운데 날짜가 없는 것(제도 안내)은 최근 소식으로 세지 않는다.
  // 제목이 곧 내용인 국내 공지·자료는 소식으로 세지 않고 '기업 활용 자료' 칸에서 보여 준다.
  const items = data.newestFirst(all).filter((item) => !item.withdrawn && !isAside(item));
  const dated = items.filter((item) => data.dateOf(item));
  // 맨 위의 '새 소식' 한 줄과 '최근 소식'의 목록은 중요도가 보통 이상인 최근 소식을 먼저 놓는다(news/lead.js)
  const ordered = leadFirst(dated, today(), data.dateOf);
  const isImportant = (item) => isHigh(item) && (daysSince(data.dateOf(item)) ?? 999) <= IMPORTANT_DAYS;
  const important = items.find(isImportant);
  const lead = important || ordered[0] || items[0];
  const others = important ? items.filter((item) => isImportant(item) && item.id !== lead.id).slice(0, MORE_IMPORTANT) : [];
  const shown = new Set([lead, ...others].filter(Boolean).map((item) => item.id));
  const recent = ordered.filter((item) => !shown.has(item.id)).slice(0, RECENT_COUNT);

  fill(main,
    hero(book, events, items, dated, ordered),
    startGuide(),
    digestPanel(latestDigest(digests), items),
    toolkitPanel(all, kit),
    h("div", { class: "bento" }, [lead ? feature(lead, Boolean(important), others) : null, schedule(events), pricePanel(book), topicsPanel(items)]),
    rulesPanel(rules),
    lookupBar(),
    h("section", { class: "stack", "aria-labelledby": "h-recent" }, [
      h("div", { class: "sec-head" }, [h("h2", { id: "h-recent", text: "최근 소식" }), h("a", { href: "#news", text: `${items.length}건 모두 보기` })]),
      recent.length ? newsList(recent, { short: true, photos: photosFor(items) }) : empty(items.length ? "표시할 다른 소식이 없습니다." : "게시된 소식이 없습니다."),
    ]),
    sectors(),
  );
}
