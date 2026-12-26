// 첫 화면. 화면을 가득 채운 큰 머리(실제 사진 네 장면) 아래에 앞으로 12개월 일정, 업무별 바로가기, 주요 소식, 지난주 요약, 인증서 가격, 규제 진행 상황, 기업 활용 자료, 부문별 정보를 차례로 둔다.
// 같은 내용은 큰 머리 아래에서 한 번만 적는다. 단락마다의 모듈은 home/ 아래에, 꾸밈은 hero.css, home.css, home-panels.css, deadlines.css에 있다.
import * as data from "../data.js";
import { isHigh } from "../news/importance.js";
import { leadFirst } from "../news/lead.js";
import { isAside } from "../toolkit/shelf.js";
import { fill } from "../ui/dom.js";
import { daysSince, today } from "../ui/format.js";
import { ahead } from "./home/ahead.js";
import { digestPanel, latestDigest } from "./home/digest.js";
import { hero } from "./home/hero.js";
import { pricePanel } from "./home/pricepanel.js";
import { rulesPanel } from "./home/rulespanel.js";
import { sectors } from "./home/sectors.js";
import { stories } from "./home/stories.js";
import { toolkitPanel } from "./home/toolkit.js";
import { ways } from "./home/ways.js";

const IMPORTANT_DAYS = 45;
const MOST_IMPORTANT = 3;   // 중요한 소식을 앞에 놓되 이만큼만 놓는다. 나머지 줄은 새 소식이 차지한다

export async function render(main) {
  const [all, events, digests, book, rules, kit] = await Promise.all([data.items(), data.events(), data.digests(), data.prices(), data.regulations(), data.toolkit()]);
  // 처음에 한꺼번에 채운 소식 가운데 날짜가 없는 것(제도 안내)은 최근 소식으로 세지 않는다.
  // 제목이 곧 내용인 국내 공지·자료는 소식으로 세지 않고 '기업 활용 자료' 칸에서 보여 준다.
  const items = data.newestFirst(all).filter((item) => !item.withdrawn && !isAside(item));
  const dated = items.filter((item) => data.dateOf(item));
  // 맨 위의 '새 소식' 한 줄과 '주요 소식'의 목록은 중요도가 보통 이상인 최근 소식을 먼저 놓는다(news/lead.js)
  const ordered = leadFirst(dated, today(), data.dateOf);
  const isImportant = (item) => isHigh(item) && (daysSince(data.dateOf(item)) ?? 999) <= IMPORTANT_DAYS;
  const important = items.filter(isImportant).slice(0, MOST_IMPORTANT);
  const first = [...important, ...ordered.filter((item) => !important.includes(item))];

  fill(main,
    hero({ lead: first[0] || items[0], ordered, book, rules: rules.regulations, events }),
    ahead(events),
    ways(),
    stories(first.length ? first : items, items),
    digestPanel(latestDigest(digests), items),
    pricePanel(book),
    rulesPanel(rules),
    toolkitPanel(all, kit),
    sectors(),
  );
}
