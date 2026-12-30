// 게시 데이터 읽기. 화면 파일은 이 모듈만 거친다.
// 데이터는 이 사이트의 data/ 폴더에 있는 JSON 파일이다. 한 번 읽은 파일은 다시 읽지 않는다.

import { bookOn } from "./rules/turn.js";
import { today } from "./ui/format.js";

const cache = new Map();
const failed = new Set();   // 받지 못한 자료의 이름
// 받아 둔 것이 있어도 바뀌었는지 서버에 묻고 쓴다. 새 소식은 바로 보이고, 바뀌지 않은 파일은 다시 내려받지 않는다.
const FRESH = { cache: "no-cache" };

// 화면 모듈을 받는 동안 먼저 받기 시작한 것(js/early.js)이 있으면 그것을 쓴다. 한 번 꺼낸 것은 목록에서 지운다.
function asked(name) {
  const early = globalThis.CBAM_EARLY || {};
  const sent = early[name];
  delete early[name];
  return sent || fetch(`data/${name}.json`, FRESH);
}

// 받지 못하면 빈 자료를 돌려주되 받아 둔 것으로 치지 않는다: 화면을 다시 열면 다시 받는다.
async function load(name, fallback) {
  if (!cache.has(name)) {
    cache.set(name, asked(name)
      .then((response) => {
        if (!response.ok) throw new Error(`${name}: ${response.status}`);
        return response.json();
      })
      .then((body) => { failed.delete(name); return body; })
      .catch(() => { cache.delete(name); failed.add(name); return fallback; }));
  }
  return cache.get(name);
}

// 그 자료를 받지 못했는지. 화면이 '없다'와 '받지 못했다'를 가려 말할 때 쓴다(ui/unloaded.js).
export const missed = (name) => failed.has(name);

// 여러 자료로 만든 것을 한 번만 만들어 두고 쓴다. 그 가운데 받지 못한 자료(names)가 있으면 담아 두지 않아, 다음에 부를 때 다시 받는다.
export function once(names, make) {
  let held = null;
  return () => {
    if (!held) {
      held = make();
      held.then(() => { if (names.some(missed)) held = null; });
    }
    return held;
  };
}

export const site = () => load("site", {});
export const items = () => load("items", { items: [] }).then((body) => body.items || []);
export const topics = () => load("topics", { topics: [] }).then((body) => body.topics || []);
// 기업 활용 자료의 묶음과 상담 창구(tools/publish/toolkit.py)
export const toolkit = () => load("toolkit", { uses: [], contacts: [] }).then((body) => ({ uses: [], contacts: [], ...body }));
// 사업자 배출량 보고서 안내(tools/publish/report): 개요와 질문, 시트별 안내, 자료 점검표, 양식의 품목 목록. 읽지 못하면 null
export const reportGuide = () => load("report/guide", null);
export const reportSheets = () => load("report/sheets", null);
export const reportChecklist = () => load("report/checklist", { lead: "", sectors: [], groups: [] });
export const reportGoods = () => load("report/goods", { sectors: [], categories: {}, groups: [], codes: [] });
export const prices = () => load("prices", { prices: [] }).then((body) => ({ prices: [], upcoming: [], ...body }));
export const documents = () => load("documents", { documents: [] }).then((body) => body.documents || []);
// 문서가 걸려 있는 EU 집행위원회 화면의 이름과 주소. 화면 코드별.
export const documentPages = () => load("documents", { documents: [] }).then((body) => body.pages || {});
// 자동으로 받지 못한 문서 링크의 수. 화면 코드별.
export const unreachableDocuments = () => load("documents", { documents: [] }).then((body) => body.unreachable || {});
export const terms = () => load("terms", { terms: [] }).then((body) => body.terms || []);
export const digests = () => load("digests", { digests: [] }).then((body) => body.digests || []);
// 규제별 진행 상황: 묶음, 규제마다의 단계와 연혁. 날짜가 정해진 시행은 그날부터 바뀐 모습으로 돌려준다
export const regulations = () => load("regulations", { groups: [], regulations: [] }).then((body) => bookOn(body, today()));
// 입법 절차: EU 기관의 역할, 법령의 종류, 절차마다의 단계와 근거 자료(tools/publish/procedures.py). 없으면 빈 것으로 본다(세부 절차만 보이지 않는다)
export const procedures = () => load("procedures", {}).then((body) => ({ institutions: [], acts: [], codes: [], kinds: [], sources: {}, ...body }));
// 품목 코드 조회에 쓰는 목록: 현행 부속서(current)와 확대 개정안의 합의 문안이 더하는 품목(proposed)
export const cn = () => load("cn", { current: [], proposed: [], dropped: [] });
export const events = () => load("events", { events: [] }).then((body) => body.events || []);
// 실무 달력: 법령에 날짜가 적힌 의무 일정
export const duties = () => load("duties", { duties: [] }).then((body) => ({ duties: [], ...body }));
// 첫 신고 일정: 역할마다의 목표가 되는 신고와 그림에 띠로 놓는 기간(tools/publish/roadmap.py)
export const roadmap = () => load("roadmap", { roles: [], periods: [] }).then((body) => ({ roles: [], periods: [], ...body }));
// 역할별 준비 목록: 역할마다 챙길 일과, 항목마다 이어지는 해설서의 절·근거 조문·의무 일정(tools/publish/prepare.py)
export const prepare = () => load("prepare", { roles: [] }).then((body) => ({ roles: [], ...body }));
// CBAM 계수(무상할당을 줄여 가는 비율)의 현행 값과 개정안 값
export const factor = () => load("factor", { paths: [] }).then((body) => ({ paths: [], ...body }));
// 부속서의 기본값을 부문과 품목 묶음마다 모은 것(tools/publish/spread.py). 기본값의 분포 그림이 쓴다
export const spread = () => load("spread", { rows: [] });
// 부문별 생산공정: 공정도와 공정마다의 산정 범위(tools/publish/routes.py). 부문별 정보가 쓴다
export const routes = () => load("routes", { sectors: [] }).then((body) => body.sectors || []);
// 인증서 비용 추정의 자료(법령의 표에서 만든 품목별 CBAM 벤치마크와 기본값, 마크업 등). 품목이 많아 짧은 꼴로 실려 있다(js/calc/compute.js의 unpack이 편다).
export const calc = () => load("calc", { goods: [] });
// 영국 CBAM 비용 추정의 자료: 영국 정부가 공표한 품목별 기본값과 분기별 요율, 고시 환율(js/ukcalc/compute.js의 unpack이 편다).
export const ukcalc = () => load("ukcalc", { goods: [], quarters: [] });
// 국가별 기본값 비교의 자료: 법령의 나라별 표에 적힌 값(js/countries/compare.js의 unpack이 편다).
export const countries = () => load("countries", { countries: [] });
// 해설서의 근거 문장(tools/publish/passages.py): 장 하나의 { 절: [문단] }. 받지 못하면 빈 표
export const passages = (chapter) => (/^[a-z-]+$/.test(String(chapter)) ? load(`passages/${chapter}`, {}) : Promise.resolve({}));
// CBAM 해설서(tools/publish/handbook.py): 장과 절, 절마다의 근거 조문, 한데 모은 용어 풀이
export const handbook = () => load("handbook", { chapters: [] }).then((body) => ({ chapters: [], terms: [], ...body }));
// 해설서의 그림만 모은 것("장.절"마다 하나, tools/publish/figures/shelf.py). 다른 메뉴가 그림을 놓을 때 쓴다(js/figure/book.js)
export const figures = () => load("figures", {});
// 규정 원문: 법령의 목록과 차례, 법령 하나의 본문과 번역, 전체 규정 검색에 쓰는 글(크므로 찾을 때만 읽는다)
export const laws = () => load("laws/index", { acts: [] }).then((body) => body.acts || []);
// 목록 화면에 보이는 문서의 구성: 갈래마다의 그림(tools/laws/maps.py)
export const lawMaps = () => load("laws/maps", { maps: [] }).then((body) => body.maps || []);
// EU 공식 질의응답의 질문마다의 한 줄 답과 역할, 부문(tools/publish/qa.py). 답의 전문은 law("qa")에 있다
export const qa = () => load("qa", { size: 0 }).then((body) => ({ size: 0, roles: [], sectors: [], first: [], sections: [], ...body }));
export const law = (id) => (/^[0-9A-Za-z-]+$/.test(String(id)) ? load(`laws/${id}`, null) : Promise.resolve(null));
// 문서의 앞선 판과 견줘 달라진 문단(앞선 판을 받아 둔 문서만 있다). 없으면 null
export const changes = (id) => (/^[0-9A-Za-z-]+$/.test(String(id)) ? load(`laws/changes/${id}`, null) : Promise.resolve(null));
// 원문과 번역을 나란히 볼 수 있는 PDF의 목록(문서 id별: 원문 파일, 국문 파일, 쪽 수와 쪽의 크기)
export const pdfs = () => load("laws/pdf", { docs: {} }).then((body) => body.docs || {});
export const lawRows = () => load("laws/search", { rows: [] }).then((body) => body.rows || []);
export const guideRows = () => load("laws/search-guides", { rows: [] }).then((body) => body.rows || []);
// 하나로 묶은 소식의 옛 번호 → 남긴 소식의 번호
// 부문별 모아 보기의 자료(tools/publish/sectors.py)
export const sectors = () => load("sectors", {}).then((body) => ({ sectors: [], common: [], law: {}, ...body }));
// 글 속 용어 풀이의 자료: 글에서 표시할 용어와 풀이(tools/publish/gloss.py). 없으면 빈 것으로 본다(글에 표시가 붙지 않는다)
export const gloss = () => load("gloss", { terms: [] }).then((body) => ({ terms: [], ...body }));
// 품목 한 장 보기가 품목마다 잇는 근거 조문과 해설서의 절(tools/publish/item_sheet.py). 없으면 빈 것으로 본다(그 줄만 보이지 않는다)
export const sheet = () => load("sheet", {}).then((body) => ({ basis: [], read: [], ...body }));
// 소식, 의무 일정, 용어집과 규정 원문을 잇는 자료(tools/publish/crossrefs.py). 없으면 빈 것으로 본다(잇는 링크만 보이지 않는다)
export const refs = () => load("refs", {}).then((body) => ({ items: {}, duties: {}, terms: {}, laws: {}, read: { terms: {}, rules: {} }, ...body }));
// 글마다의 공유용 쪽이 있는 화면(tools/publish/share). 없으면 지금 주소를 그대로 보낸다
export const share = () => load("share", { folder: "s", pages: {} });
export const moved = () => load("moved", { moved: {} }).then((body) => body.moved || {});

// 판 비교 결과는 문서마다 따로 있어서 필요할 때만 읽는다.
export function diff(path) {
  return fetch(path, FRESH).then((response) => (response.ok ? response.json() : null)).catch(() => null);
}

// 소식의 날짜: 원문의 게시일. 게시일이 없으면 이 사이트에 실린 날을 쓴다.
// 다만 처음에 한꺼번에 채운 소식(backfill) 가운데 게시일이 없는 것은 날짜가 없는 것으로 본다(실린 날이 소식의 날짜가 아니다).
export function dateOf(item) {
  return String(item.published || (item.backfill ? "" : item.listed) || "");
}

// 날짜가 늦은 것부터. 날짜가 같으면 목록에 오른 날이 늦은 것부터. 날짜가 없는 것은 맨 뒤로 간다.
export function newestFirst(list) {
  return [...list].sort((a, b) => dateOf(b).localeCompare(dateOf(a)) || String(b.listed || "").localeCompare(String(a.listed || "")));
}
