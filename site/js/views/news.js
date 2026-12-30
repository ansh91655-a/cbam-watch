// 소식. 왼쪽에 주제 메뉴, 오른쪽에 소식. 최신순으로 먼저 열고(기본) 주제별로 나눠 볼 수도 있다. 고른 보기 방식은 이 브라우저에 기억한다(ui/keep.js).
// 최신순과 주제를 고른 화면에서는 달마다 한 판으로 묶고 머리를 달아 지난 소식을 거슬러 보기 쉽게 한다.
// 제목이 곧 내용인 국내 기관의 공지·자료와 월간 동향은 목록과 건수에서 빼고 기업 활용 자료(#toolkit)에서 보여 준다. 옛 주소(#news-notices)로 오면 그리로 넘긴다.
// #news-recent는 최근 30일의 소식만 최신순으로 보여 준다. 첫 화면의 '최근 30일 소식' 칸이 센 것과 같다(news/recent.js).
import * as data from "../data.js";
import { IMPORTANCE } from "../news/importance.js";
import { photosFor } from "../news/photo.js";
import { PERIODS, RECENT, RECENT_DAYS, within } from "../news/recent.js";
import { moveTo } from "../router.js";
import { isAside, isTool, TOOLKIT } from "../toolkit/shelf.js";
import { band } from "../ui/band.js";
import { newsList } from "../ui/card.js";
import { empty, fill, h } from "../ui/dom.js";
import { today } from "../ui/format.js";
import { recall, remember } from "../ui/keep.js";
import { select } from "../ui/select.js";
import { loadTopics, topicAbout, topicList, topicName, topicOf } from "../ui/topics.js";
import { unloaded } from "../ui/unloaded.js";

const PAGE = 20;
const PER_TOPIC = 3;
const PREVIEW_FROM = 8;     // 주제마다 앞에 보일 소식을 이만큼의 새 소식 가운데에서 고른다
const KEEP_MS = 180;        // 글자를 넣는 동안에는 이만큼 쉬었을 때 조건을 남긴다
const ORDER = "cbam.news.order";   // 기억하는 보기 방식의 이름. 값은 BY_TOPIC이나 BY_DATE
const BY_TOPIC = "topic";
const BY_DATE = "date";
const NOTICES = "notices";  // 없앤 화면(국내 공지·자료)의 주소에 쓰던 값

// 주제마다 앞에 보일 소식: 새 소식 몇 건 가운데 요약이 있는 것을 먼저 고르고(제목이 곧 내용인 한 줄 소식은 그다음), 날짜 차례로 놓는다
function preview(rows) {
  const recent = rows.slice(0, PREVIEW_FROM);
  const picked = new Set([...recent.filter((item) => !item.brief), ...recent.filter((item) => item.brief)].slice(0, PER_TOPIC));
  return recent.filter((item) => picked.has(item));
}

export async function render(main, arg) {
  if (arg === NOTICES) return moveTo(`#${TOOLKIT}`);
  const all = data.newestFirst(await data.items());
  const news = all.filter((item) => !isAside(item));   // 이 화면이 다루는 소식
  const tools = all.filter(isTool);
  const photos = photosFor(all);
  if (data.missed("topics")) await loadTopics();   // 시작할 때 주제 목록을 받지 못했으면 다시 받는다
  const topics = topicList();
  const onRecent = arg === RECENT;
  const picked = topics.some((topic) => topic.code === arg) ? arg : "";
  const kinds = [...new Set(news.map((item) => item.kind).filter(Boolean))].sort();
  const years = [...new Set(news.map((item) => data.dateOf(item).slice(0, 4)).filter(Boolean))].sort().reverse();
  const now = today();
  // when: 기간 조건. "d30"처럼 d로 시작하면 최근 며칠, "2026"처럼 네 자리이면 그해, ""이면 전체
  // 고른 조건과 펼친 줄 수는 방문 기록에 남겨, 소식을 읽고 뒤로 가면 보던 목록에서 이어서 본다
  const state = { text: "", kind: "", importance: "", when: onRecent ? `d${RECENT_DAYS}` : "", latest: recall(ORDER) !== BY_TOPIC, shown: PAGE, ...(window.history.state || {}).news };
  const body = h("div", { class: "stack-l" });
  const count = h("p", { class: "count", role: "status" });
  const more = h("button", { class: "btn", type: "button", text: "더 보기", onclick: () => { state.shown += PAGE; keep(); draw(); } });

  const keep = () => window.history.replaceState({ news: { ...state } }, "");
  let timer = null;
  function keepSoon() {   // 글자마다 남기면 브라우저가 막을 수 있다. 그 사이에 다른 화면으로 갔으면 그 화면의 기록을 건드리지 않는다
    clearTimeout(timer);
    timer = setTimeout(() => { if (body.isConnected) keep(); }, KEEP_MS);
  }

  function matches(item) {
    if (picked && topicOf(item) !== picked) return false;
    if (state.kind && item.kind !== state.kind) return false;
    if (state.importance && item.importance !== state.importance) return false;
    if (state.when.startsWith("d") ? !within(data.dateOf(item), now, Number(state.when.slice(1))) : (state.when && data.dateOf(item).slice(0, 4) !== state.when)) return false;
    if (!state.text) return true;
    const haystack = `${item.title} ${item.summary} ${item.sourceName} ${topicName(topicOf(item))} ${(item.topics || []).join(" ")}`.toLowerCase();
    return state.text.toLowerCase().split(/\s+/).filter(Boolean).every((word) => haystack.includes(word));
  }

  function grouped(found) {
    const groups = topics.map((topic) => {
      const mine = found.filter((item) => topicOf(item) === topic.code);
      return { topic, mine, first: preview(mine) };
    }).filter(({ mine }) => mine.length);
    return groups.map(({ topic, mine, first }) => h("section", { class: "news-group", "aria-labelledby": `h-topic-${topic.code}` }, [
      h("div", { class: "sec-head" }, [
        h("h2", { id: `h-topic-${topic.code}`, text: topic.name }),
        topic.about ? h("p", { class: "topic-note", text: topic.about }) : null,
        mine.length > PER_TOPIC ? h("a", { href: `#news-${topic.code}`, "aria-label": `${topic.name} 소식 ${mine.length}건 모두 보기`, text: `${mine.length}건 모두 보기` }) : h("span", { class: "count", text: `${mine.length}건` }),
      ]),
      newsList(first, { topic: false, photos }),
    ]));
  }

  // 날짜가 늦은 것부터 늘어놓고, 달마다 한 판으로 묶는다. 한 주제만 볼 때는 줄마다 주제를 되풀이해 적지 않는다.
  function byMonth(found) {
    const months = new Map();
    const sizes = new Map();   // 달마다의 모든 건수(아직 펼치지 않은 소식까지)
    for (const item of found) sizes.set(data.dateOf(item).slice(0, 7), (sizes.get(data.dateOf(item).slice(0, 7)) || 0) + 1);
    for (const item of found.slice(0, state.shown)) {
      const key = data.dateOf(item).slice(0, 7);
      months.set(key, [...(months.get(key) || []), item]);
    }
    return [...months].map(([key, mine]) => h("section", { class: "news-group", "aria-labelledby": `h-month-${key || "none"}` }, [
      h("div", { class: "sec-head" }, [
        h("h2", { id: `h-month-${key || "none"}`, text: key ? `${key.slice(0, 4)}년 ${Number(key.slice(5, 7))}월` : "날짜 없음" }), h("span", { class: "count", text: `${sizes.get(key)}건` })]),
      newsList(mine, { topic: !picked, photos }),
    ]));
  }

  // 목록 위의 알림: 지원사업, 교육, 매뉴얼은 기업 활용 자료에 모여 있음을 알린다(국내 동향과 전체를 볼 때만)
  function elsewhere() {
    if (!tools.length || (picked && picked !== "korea") || onRecent) return null;
    return h("p", { class: "news-hint" }, [
      `지원사업, 설명회, 매뉴얼, 서식 ${tools.length}건은 기업 활용 자료에서 종류별로 제공합니다. `, h("a", { href: `#${TOOLKIT}`, text: "기업 활용 자료 보기" })]);
  }

  function draw() {
    const found = news.filter(matches);
    const filtered = Boolean(state.text || state.kind || state.importance || state.when);
    count.textContent = `${found.length}건`;
    body.classList.toggle("news-whole", Boolean(state.text));   // 찾은 말이 요약의 뒤쪽에 있어도 보이게 한다
    // 조건(검색어, 기간, 종류, 중요도)을 건 동안에는 주제로 나누지 않고 최신순으로 보여 준다. 보는 방법의 단추도 그 모습을 따른다
    // (눌린 단추와 목록이 어긋나지 않게). 조건을 풀면 고른 방법으로 돌아간다.
    byTopic.disabled = filtered;
    byTopic.title = filtered ? "검색 조건을 적용하면 최신순으로 표시됩니다" : "";
    byTopic.setAttribute("aria-pressed", String(!state.latest && !filtered));
    byDate.setAttribute("aria-pressed", String(state.latest || filtered));
    if (!found.length) {
      fill(body, empty("조건에 맞는 소식이 없습니다. 검색어나 조건을 변경해 주세요."));
      more.hidden = true;
    } else if (!picked && !state.latest && !filtered) {
      fill(body, grouped(found));
      more.hidden = true;
    } else {
      fill(body, byMonth(found));
      more.hidden = found.length <= state.shown;
      more.textContent = `더 보기 (남은 ${found.length - state.shown}건)`;
    }
  }

  const side = h("nav", { class: "side-nav side-topics", "aria-label": "주제" }, [
    h("a", { href: "#news", "aria-current": picked || onRecent ? null : "true" }, [h("span", { text: "전체" }), h("span", { class: "n", text: news.length })]),
    ...topics.map((topic) => {
      const size = news.filter((item) => topicOf(item) === topic.code).length;
      if (!size && topic.code === "etc") return null;
      return h("a", { href: `#news-${topic.code}`, "data-topic": topic.code, "aria-current": picked === topic.code ? "true" : null, "data-empty": size ? null : "true" },
        [h("span", { class: "topic-mark", text: topic.name }), h("span", { class: "n", text: size })]);
    }),
    tools.length ? h("a", { class: "side-apart", href: `#${TOOLKIT}` },
      [h("span", { text: "기업 활용 자료" }), h("span", { class: "n", text: tools.length })]) : null,
  ]);

  const reset = (key, save = keep) => (event) => { state[key] = event.target.value; state.shown = PAGE; save(); draw(); };
  const byDate = h("button", { type: "button", text: "최신순", "aria-pressed": "true" });
  const byTopic = h("button", { type: "button", text: "주제별", "aria-pressed": "false" });
  const setMode = (latest) => () => {
    state.latest = latest;
    state.shown = PAGE;
    remember(ORDER, latest ? BY_DATE : BY_TOPIC);
    keep();
    draw();
  };
  byTopic.addEventListener("click", setMode(false));
  byDate.addEventListener("click", setMode(true));
  const filters = h("div", { class: "filters" }, [
    picked ? null : h("div", { class: "seg", role: "group", "aria-label": "보기 방식" }, [byDate, byTopic]),
    h("label", { class: "field field-grow", for: "news-q" }, [h("span", { text: "검색" }), h("input", { id: "news-q", type: "search", placeholder: "제목, 요약, 출처", value: state.text, oninput: reset("text", keepSoon) })]),
    select("news-when", "기간", [...PERIODS.map((days) => ({ value: `d${days}`, text: `최근 ${days}일` })), ...years.map((year) => ({ value: year, text: `${year}년` }))], reset("when"), state.when),
    kinds.length > 1 ? select("news-kind", "종류", kinds, reset("kind"), state.kind) : null,
    select("news-importance", "중요도", IMPORTANCE, reset("importance"), state.importance),
    count,
  ]);
  const recentName = `최근 ${RECENT_DAYS}일`;
  const title = onRecent ? `소식: ${recentName}` : (picked ? `소식: ${topicName(picked)}` : "소식");
  const about = onRecent ? `최근 ${RECENT_DAYS}일 동안의 소식을 최신순으로 표시합니다. 기간을 '전체'로 변경하면 2025년 1월 이후 소식을 모두 확인할 수 있습니다.`
    : (picked ? topicAbout(picked) : "2025년 1월 이후의 CBAM 소식을 최신순으로 정리했습니다. 제목을 선택하면 국문 요약과 원문 링크를 확인할 수 있습니다.");
  if (data.missed("items") || data.missed("topics")) {
    fill(main, band(title, about, null, "news"), unloaded("소식을"));
    return onRecent ? `${recentName} 소식` : "";
  }
  fill(main,
    band(title, about, null, "news"),
    h("div", { class: "with-side" }, [h("aside", { class: "side" }, side), h("div", { class: "news-main" }, [filters, elsewhere(), body, more])]),
  );
  draw();
  return onRecent ? `${recentName} 소식` : "";
}
