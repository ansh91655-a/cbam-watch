// 배출량 보고서 안내의 옆 메뉴: 개요, A~K 시트, 요약본, 그리고 찾아 쓰는 것(품목별 입력 항목, 자료 점검표, 자주 묻는 질문).
import { hrefOf } from "../../report/place.js";
import { h } from "../../ui/dom.js";
import { icon } from "../../ui/icons.js";

const TOOLS = [["goods", "품목별 입력 항목", "search"], ["check", "자료 점검표", "checklist"], ["faq", "자주 묻는 질문", "chat"]];

function line(href, mark, name, current, apart) {
  return h("a", { href, "aria-current": current ? "true" : null, class: apart ? "side-apart" : null }, [mark, h("span", { text: name })]);
}

const picture = (name) => h("span", { class: "chipicon" }, icon(name, 17));

export function side(sheets, result, place) {
  const on = (part, value = "") => place.part === part && (part !== "sheet" || place.value === value);
  return h("aside", { class: "side rep-side" }, h("nav", { class: "side-nav", "aria-label": "배출량 보고서 안내의 목차" }, [
    line(hrefOf(), picture("guide"), "개요", on("home")),
    ...sheets.map((sheet) => line(hrefOf(sheet.id), h("span", { class: "chipicon rep-tile", text: sheet.id.toUpperCase() }), sheet.title, on("sheet", sheet.id))),
    line(hrefOf("result"), picture("file"), result.title, on("result")),
    ...TOOLS.map(([part, name, mark], at) => line(hrefOf(part), picture(mark), name, on(part), at === 0)),
  ]));
}
