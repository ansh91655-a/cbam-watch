// 배출량 보고서 안내의 주소와 차례. 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_report.py).
// #report(개요), #report-b(B 시트), #report-result(요약본과 도구 시트), #report-goods[.<CN 코드>], #report-check[.<부문>], #report-faq[.<질문>]

export const REPORT = "report";
const PAGES = new Set(["goods", "check", "faq"]);

// 주소의 값을 { part, value }로 가른다. part: home, sheet(value는 시트의 id), result, goods, check, faq. 없는 이름이면 known이 false이고 개요로 본다.
export function placeOf(arg, sheetIds) {
  const text = String(arg || "");
  const at = text.indexOf(".");
  const name = at < 0 ? text : text.slice(0, at);
  const value = at < 0 ? "" : text.slice(at + 1);
  if (!name) return { part: "home", value: "", known: true };
  if (name === "result") return { part: "result", value: "", known: true };
  if (PAGES.has(name)) return { part: name, value, known: true };
  if (sheetIds.includes(name)) return { part: "sheet", value: name, known: true };
  return { part: "home", value: "", known: false };
}

export const hrefOf = (part = "", value = "") => `#${REPORT}${part ? `-${part}` : ""}${value ? `.${value}` : ""}`;

// 시트를 넘겨 보는 차례: 개요, A~K 시트, 요약본. at번째의 앞과 뒤를 돌려준다(없으면 null).
export function around(sheets, result, id) {
  const line = [{ href: hrefOf(), name: "개요", mark: "" },
    ...sheets.map((sheet) => ({ href: hrefOf(sheet.id), name: sheet.title, mark: sheet.id.toUpperCase(), id: sheet.id })),
    { href: hrefOf("result"), name: result.title, mark: "", id: "result" }];
  const at = line.findIndex((one) => one.id === id);
  return { prev: line[at - 1] || null, next: line[at + 1] || null };
}
