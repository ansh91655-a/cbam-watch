// 시작 지점. 사이트 정보를 읽어 머리글과 바닥글을 채우고, 주소에 맞는 화면을 그린다.
import * as data from "./data.js";
import { reportLine } from "./feedback/line.js";
import { note } from "./feedback/origin.js";
import { markNav, onRoute } from "./router.js";
import { freshness } from "./ui/fresh.js";
import { empty, h, moreHint } from "./ui/dom.js";
import { allMenu } from "./ui/allmenu.js";
import { watch } from "./ui/motion.js";
import { navInk } from "./ui/navink.js";
import { navMenu } from "./ui/navmenu.js";
import { scrollCue } from "./ui/scrollcue.js";
import { showPicked } from "./ui/sidenav.js";
import { siteSearch } from "./ui/sitesearch.js";
import { loadTopics } from "./ui/topics.js";
import { render as home } from "./views/home.js";
import { render as news } from "./views/news.js";
import { render as toolkit } from "./views/toolkit.js";
import { render as report } from "./views/report.js";
import { render as item } from "./views/item.js";
import { render as rules } from "./views/rules.js";
import { render as procedure } from "./views/procedure.js";
import { render as price } from "./views/price.js";
import { render as calendar } from "./views/calendar.js";
import { render as calc } from "./views/calc.js";
import { render as ukcalc } from "./views/ukcalc.js";
import { render as countries } from "./views/countries.js";
import { render as roadmap } from "./views/roadmap.js";
import { render as prepare } from "./views/prepare.js";
import { render as docs } from "./views/docs.js";
import { render as laws } from "./views/laws.js";
import { render as qa } from "./views/qa.js";
import { render as law } from "./views/law.js";
import { render as changes } from "./views/changes.js";
import { render as pdf } from "./views/pdf.js";
import { render as terms } from "./views/terms.js";
import { render as cn } from "./views/cn.js";
import { render as sector } from "./views/sector.js";
import { render as handbook } from "./views/handbook.js";
import { render as about } from "./views/about.js";
import { render as feedback } from "./views/feedback.js";
import { render as design } from "./views/design.js";
import { render as search } from "./views/search.js";
import { render as missing } from "./views/missing.js";

const VIEWS = { home, news, toolkit, report, item, rules, procedure, price, calc, ukcalc, countries, calendar, roadmap, prepare, docs, laws, qa, law, changes, pdf, terms, cn, sector, handbook, about, feedback, design, search, missing };
// 브라우저 탭에 적는 화면 이름. 화면이 이름을 돌려주면(소식 하나의 제목 등) 그것을 쓴다.
const NAMES = { news: "소식", toolkit: "기업 활용 자료", report: "사업자 배출량 보고서 작성 안내", item: "소식", rules: "규제", procedure: "입법 절차", price: "인증서 가격", calc: "EU CBAM 인증서 비용 추정", ukcalc: "영국 CBAM 비용 추정", countries: "국가별 기본값 비교", calendar: "일정", roadmap: "첫 CBAM 신고까지의 일정", prepare: "역할별 준비 목록", docs: "문서 자료실", laws: "규정 원문", qa: "EU 공식 질의응답", pdf: "PDF 나란히 보기", law: "규정 원문", changes: "개정 비교", terms: "용어집", cn: "품목 코드 조회", sector: "부문별 정보", handbook: "CBAM 해설서", about: "이용 안내", feedback: "의견 보내기", design: "색 변형", search: "검색" };
const SITE_NAME = "CBAM 규제동향";
const fresh = { site: null };   // 다 받은 site.json. 받기 전에는 불러오는 중이라고 적는다

// 글을 날짜의 가운데에서 줄이 나뉘지 않는 조각들로.
function unbroken(text) {
  return text.split(/(\d{4}-\d{2}-\d{2}(?: \d{2}:\d{2})?)/).filter(Boolean).map((piece) => (/^\d{4}-/.test(piece) ? h("span", { class: "nb", text: piece }) : piece));
}

// 화면마다 있는 '출처 확인'과 날짜의 자리를 채운다. 메뉴의 머리에는 그 메뉴의 날짜를, 바닥글에는 사이트 전체의 날짜를 적는다(ui/fresh.js).
function stamp() {
  for (const node of document.querySelectorAll("[data-fresh], #freshness")) {
    const now = fresh.site ? freshness(fresh.site, node.id === "freshness" ? "" : fresh.view) : { text: "데이터를 불러오는 중", state: "ok" };
    node.replaceChildren(h("span", {}, unbroken(now.text)));
    node.dataset.state = now.state;
  }
}

async function fillChrome() {
  const site = await data.site();
  const stage = document.getElementById("stage");
  if (site.stage) {
    stage.textContent = site.stage;
    stage.hidden = false;
  }
  fresh.site = site;
  stamp();
  document.getElementById("notice").textContent = site.notice || "";
  document.getElementById("independent").textContent = site.independent || "";
  // 만든 사람의 이름과 연락처. 주소는 설정 파일에 둘로 나눠 두고 여기에서 잇는다(자동 수집 프로그램에 덜 걸리도록).
  const maker = document.getElementById("maker");
  const address = site.maker && site.maker.user && site.maker.host ? `${site.maker.user}@${site.maker.host}` : "";
  if (address) {
    maker.replaceChildren(h("span", { text: `Made by ${site.maker.name || ""}`.trim() }), h("a", { href: `mailto:${address}`, text: address }));
    maker.hidden = false;
  }
  if ((site.features || {}).subscribe) openSubscribe();
  const operator = document.getElementById("operator");
  if (site.operator) {
    operator.textContent = `운영 ${site.operator}`;
    operator.hidden = false;
  }
  await topicsReady;
  navMenu(document.querySelector(".site-nav"), site);  // 주 메뉴의 펼침 목록(주제는 topics.json, 규제 묶음과 해는 site.json을 따른다)
  allMenu(document.getElementById("all-menu"), site);   // 머리글 오른쪽 끝의 '전체 메뉴' 단추
}

// 새 소식 받아 보기(구독 안내 창). 설정(site.config.json의 features.subscribe)에서 켰을 때만 연다.
// 꺼 둔 동안에는 단추도 만들지 않고 그 모듈(ui/subscribe.js)도 불러오지 않는다. 지금은 닫아 두었다.
function openSubscribe() {
  const foot = document.getElementById("foot-feeds");
  foot.replaceChildren(h("button", { type: "button", class: "linklike", "data-open": "subscribe", text: "새 소식 받아 보기(RSS)" }));
  foot.hidden = false;
  for (const [title, href] of [["CBAM 규제동향: 새 소식", "feed.xml"], ["CBAM 규제동향: 규제 변경", "rules.xml"]]) {  // 피드 리더가 주소를 찾을 수 있게 알린다
    document.head.append(h("link", { rel: "alternate", type: "application/atom+xml", title, href }));
  }
  // 화면이 바뀌면서 새로 그려지는 단추(data-open)도 듣도록 문서 전체에서 누름을 듣는다. 창을 띄울 수 없는 오래된 브라우저에서는 구독 주소로 바로 보낸다.
  document.addEventListener("click", async (event) => {
    if (!(event.target instanceof Element && event.target.closest("[data-open='subscribe']"))) return;
    if (!(await import("./ui/subscribe.js")).openSubscribe()) location.href = "feed.xml";
  });
}

// '본문으로 건너뛰기'는 주소를 바꾸지 않고 본문으로 초점만 옮긴다(주소가 바뀌면 화면을 다시 그리게 된다).
function wireSkip() {
  const skip = document.querySelector(".skip");
  if (!skip) return;
  skip.addEventListener("click", (event) => {
    event.preventDefault();
    const main = document.getElementById("main");
    main.focus();
    main.scrollIntoView();
  });
}

// 색 변형을 미리 보는 중이면 화면 아래에 어느 변형인지와 돌아갈 길을 보여 준다.
function previewBar() {
  const theme = window.CBAM_THEME || {};
  if (!theme.preview) return;
  document.body.append(h("aside", { class: "preview-bar", "aria-label": "색 변형 미리 보기" }, [
    h("span", { text: `'${theme.name}' 색으로 보는 중입니다.` }),
    h("a", { href: "#design", text: "다른 색 보기" }),
  ]));
}

// 주 메뉴의 밑줄을 옮기는 것과, 스크롤에 따라 바뀌는 것(머리글 그림자, 읽는 자리 표시, 맨 위로 가는 단추).
// 좁은 화면에서 주 메뉴가 줄을 넘치면 오른쪽 끝을 흐리게 해 더 있음을 알린다(css/layout.css의 data-more).
const placeInk = navInk(moreHint(document.querySelector(".site-nav")));
const cueView = scrollCue();
const showReport = reportLine(document.getElementById("main"));  // 내용을 싣는 화면의 끝에 놓는 한 줄: 의견 보내기

// 브라우저 탭과 방문 기록에 적는 화면 이름: 화면이 돌려준 이름, 없으면 화면의 제목(규제나 주제의 이름이 들어 있다), 그것도 없으면 메뉴의 이름
function nameOf(view, given, main) {
  if (typeof given === "string" && given) return given;
  const heading = view === "home" ? null : main.querySelector("h1");
  return (heading && heading.textContent.trim()) || NAMES[view] || "";
}

let turn = 0;  // 몇 번째로 그리는 화면인지

async function show(route) {
  const mine = ++turn;
  note(route.name, NAMES[route.name], location.hash);  // 의견에 붙일 '방금 보던 화면'. 이름은 다 그린 뒤에 다시 적는다
  markNav(route.name);
  placeInk();
  const main = document.getElementById("main");
  delete document.body.dataset.wide;  // 넓게 쓰는 화면(규정 원문과 번역을 나란히 보는 화면)이 스스로 켠다
  let title = "";
  try {
    title = await VIEWS[route.name](main, route.arg);
  } catch (error) {
    main.replaceChildren(empty("화면을 불러오지 못했습니다. 잠시 후 다시 시도해 주세요."));
  }
  if (mine === turn) {  // 그리는 사이에 다른 화면으로 옮겨 갔으면 그 화면의 이름을 덮지 않는다. 화면이 제 주소를 고쳐 적기도 하므로(#prepare → #prepare-operator) 주소로 가리지 않는다
    const name = nameOf(route.name, title, main);
    document.title = [name, SITE_NAME].filter(Boolean).join(" - ");
    note(route.name, name, location.hash);
    showReport(route.name);
  }
  delete document.documentElement.dataset.opening;  // 여는 동안의 빈 틀에만 쓰는 표시(js/early.js)
  fresh.view = route.name;
  stamp();
  showPicked(main);  // 좁은 화면에서 가로로 넘겨 보는 고르기 줄에서 고른 것이 보이게 한다(ui/sidenav.js)
  watch(main);  // 새로 그린 것들이 화면에 들어올 때 차례로 나타나게 한다(ui/motion.js)
  cueView();
}

const topicsReady = loadTopics();
fillChrome();
wireSkip();
previewBar();
siteSearch();
topicsReady.then(() => onRoute(show));
