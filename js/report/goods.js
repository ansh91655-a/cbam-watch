// 품목별 입력 항목의 셈: 양식의 품목 목록(tools/publish/report/goods.py가 뽑은 것)을 펴고, CN 코드나 품목 이름으로 찾는다.
// 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_report.py).
import { digits } from "../cn/match.js";
import { codeIn } from "../search/codes.js";

const LEAST = 4;  // 코드는 넷째 자리까지는 적어야 찾는다
const SHARED = 6;  // 여러 나라가 함께 쓰는 HS 코드의 자릿수. 한국의 10자리 코드(HSK)는 그 아래가 EU와 다르다

// 짧게 실은 자료를 편다: codes의 한 줄은 [숫자만, 적는 꼴, 묶음의 자리, 영문 품명, 벤치마크 유형의 글자들]
export function unpack(book) {
  const groups = (book.groups || []).map((group, at) => ({ ...group, at, codes: [] }));
  const codes = (book.codes || []).map(([code, shown, at, en, letters]) => ({ code, shown, en, letters: [...(letters || "")], group: groups[at] }));
  for (const one of codes) one.group.codes.push(one);
  return { sectors: book.sectors || [], categories: book.categories || {}, groups, codes };
}

const squeeze = (text) => String(text || "").toLowerCase().replace(/\s+/g, "");

// 찾은 것: { state, query, codes, groups, loose }. state는 empty(찾는 말이 없음), short(자릿수가 모자람), one(품목 하나), many(여럿), names(이름으로 찾은 묶음), none(없음)
// loose: 같은 코드가 없어 앞 6자리(query)가 같은 코드를 대신 찾았다
export function look(text, goods) {
  const asked = String(text || "").trim();
  const nothing = { codes: [], groups: [], loose: false };
  if (!asked) return { ...nothing, state: "empty", query: "" };
  const code = codeIn(asked) || (/^[\d\s.]+$/.test(asked) ? digits(asked) : "");
  if (code) {
    if (code.length < LEAST) return { ...nothing, state: "short", query: code };
    // 목록의 코드가 더 짧으면(8자리) 적은 코드(10자리)가 그 안에 든 것이다. 똑같은 코드가 있으면 그것만 본다
    const same = goods.codes.filter((one) => one.code === code);
    const found = same.length ? same : goods.codes.filter((one) => one.code.startsWith(code) || code.startsWith(one.code));
    if (found.length) return { ...nothing, state: found.length === 1 ? "one" : "many", query: code, codes: found };
    const head = code.slice(0, SHARED);
    const near = code.length > SHARED ? goods.codes.filter((one) => one.code.startsWith(head)) : [];
    return near.length ? { ...nothing, state: "many", query: head, codes: near, loose: true } : { ...nothing, state: "none", query: code };
  }
  const key = squeeze(asked);
  const named = goods.groups.filter((group) => [group.ko, group.en, (goods.categories[group.category] || {}).ko, group.category].some((name) => squeeze(name).includes(key)));
  return { ...nothing, state: named.length ? "names" : "none", query: asked, groups: named };
}

// 품목 하나에 대해 양식에서 입력하거나 확인할 것
export function facts(one, goods) {
  const category = goods.categories[one.group.category] || { ko: one.group.category, routes: [], params: [] };
  const sector = goods.sectors.find(([key]) => key === one.group.sector);
  return {
    sector: one.group.sector, sectorName: sector ? sector[1] : "",
    category: category.ko, categoryEn: one.group.category, group: one.group.ko, groupEn: one.group.en,
    bubble: one.group.bubble, indirect: one.group.indirect, gases: one.group.gases, unit: one.group.unit,
    routes: category.routes.map(([ko, en]) => ({ ko, en })),
    params: category.params.map(([ko, en, auto]) => ({ ko, en, auto: auto === "auto" })),
    letters: one.letters,
  };
}
