// 사업자 배출량 보고서 작성 안내. EU 집행위원회의 공식 양식(엑셀)을 시트별로 설명하고, 품목별 입력 항목과 자료 점검표를 둔다.
// 주소: #report(개요), #report-b(시트), #report-result(요약본과 도구 시트), #report-goods[.<CN 코드>], #report-check[.<부문>], #report-faq[.<질문>].
// 글은 data/report/에 있고 tools/publish/report가 양식, 사용 설명서, 법령과 대조해 싣는다. 화면마다 views/report/의 모듈이 그린다.
import * as data from "../data.js";
import { unpack } from "../report/goods.js";
import { hrefOf, placeOf } from "../report/place.js";
import { rename } from "../router.js";
import { band } from "../ui/band.js";
import { empty, fill, h } from "../ui/dom.js";
import { groupTabs } from "../ui/tabs.js";
import { checkPage } from "./report/check.js";
import { faqPage, reach } from "./report/faq.js";
import { goodsPage } from "./report/goods.js";
import { overview } from "./report/overview.js";
import { resultPage } from "./report/result.js";
import { side } from "./report/side.js";
import { sheetPage } from "./report/sheet.js";

const TITLE = "사업자 배출량 보고서 작성 안내";
const SHORT = "EU 집행위원회가 공개한 공식 양식의 시트별 국문 안내입니다.";   // 개요가 아닌 화면의 머리에 적는 짧은 설명
const NAMES = { result: "요약본과 도구 시트", goods: "품목별 입력 항목", check: "자료 점검표", faq: "자주 묻는 질문" };

// 화면마다의 내용. 큰 자료(품목 목록, 문서 목록)는 그 화면에서만 읽는다
async function body(place, guide, book) {
  if (place.part === "sheet") return sheetPage(book.sheets.find((sheet) => sheet.id === place.value), book.sheets, book.result);
  if (place.part === "result") return resultPage(book.sheets, book.result);
  if (place.part === "goods") {
    const [goods, calc] = await Promise.all([data.reportGoods(), data.calc()]);
    return goodsPage(unpack(goods), Object.fromEntries((calc.routes || []).map((route) => [route.key, route.name])), place.value);
  }
  if (place.part === "check") return checkPage(await data.reportChecklist(), place.value);
  if (place.part === "faq") return faqPage(guide.faq);
  return overview(guide, book.sheets, book.result, await data.documents());
}

export async function render(main, arg) {
  const [guide, book] = await Promise.all([data.reportGuide(), data.reportSheets()]);
  if (!guide || !book) {
    fill(main, band(TITLE, "", groupTabs("report"), "report"), empty("안내 자료를 불러오지 못했습니다. 잠시 후 다시 시도해 주세요."));
    return TITLE;
  }
  const place = placeOf(arg, book.sheets.map((sheet) => sheet.id));
  if (!place.known) rename(hrefOf());   // 없는 시트를 적은 주소는 개요의 주소로 고쳐 둔다
  const page = await body(place, guide, book);
  fill(main,
    band(TITLE, place.part === "home" ? guide.lead.text : SHORT, groupTabs("report"), "report"),
    h("div", { class: "with-side rep" }, [side(book.sheets, book.result, place), h("div", { class: "stack-l rep-body" }, page)]),
  );
  if (place.part === "faq" && place.value) setTimeout(() => reach(place.value), 0);
  if (place.part === "home") return TITLE;
  const sheet = book.sheets.find((one) => one.id === place.value);
  return `${place.part === "sheet" ? `${sheet.id.toUpperCase()}. ${sheet.title}` : NAMES[place.part]} - ${TITLE}`;
}
