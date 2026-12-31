// 국가별 기본값 비교의 셈. 화면과 떨어져 있어 시험할 수 있다(tests/test_countries.py가 node로 돌린다).
// 값은 법령의 나라별 표에서 온 것이고(data/countries.json), 품목과 벤치마크, 마크업, 인증서의 셈은 인증서 비용 추정의 것을 그대로 쓴다(data/calc.json, js/calc/compute.js).
//   쓰는 표 = 수입 연도에 적용되는 표. 개정 규정이 바꾼 나라에는 그해부터 바뀐 표를 쓴다(book.changes)
//   적용하는 기본값 = 그 나라의 표에 적힌 값. 값이 없으면 '그 밖의 나라와 영역' 표의 값(기본값 이행규정 부속서 I의 규칙)
//   인증서(제품 1톤당) = 총배출 기본값 × (1 + 마크업) − 벤치마크 × CBAM 계수 × 부문 간 보정계수. 벤치마크는 그 나라의 표에 적힌 생산경로의 값이다(무상할당 조정 이행규정 부속서 5.1)
import { defaultBenchmarkAt, estimate, routesOf } from "../calc/compute.js";

export const HOME = "KR";

// 사이트에 실린 짧은 꼴을 찾기 쉬운 꼴로 편다.
export function unpack(raw) {
  const name = ([code, ko, en]) => ({ code, ko, en });
  return { ...raw, other: name(raw.other), countries: raw.countries.map(name), at: new Map(raw.rows.map((row, index) => [row, index])) };
}

const rowKey = (pair) => String(pair.row.shown).replace(/\D/g, "");

// 그해 수입분에 적용하는 나라의 표. 개정 규정이 바꾼 표가 있으면 그해까지 나온 것 가운데 가장 새것이다(changes는 이른 해부터 적혀 있다)
function tableOf(book, code, year) {
  const change = (book.changes || []).filter((one) => one.from <= year && one.values[code]).pop();
  return (change || book).values[code] || [];
}

// 나라의 표에 적힌 값. 없으면 null
export function listed(book, code, pair, year) {
  const found = tableOf(book, code, year)[book.at.get(rowKey(pair))];
  return found ? { direct: found[0], indirect: found[1], total: found[2], routes: [...found[3]] } : null;
}

// 그 나라에서 생산한 제품에 적용하는 값: { direct, indirect, total, routes, own(그 나라의 표에 적힌 값인지) }
export function applied(book, code, pair, year) {
  const own = listed(book, code, pair, year);
  if (own) return { ...own, own: true };
  const other = listed(book, book.other.code, pair, year);
  return other ? { ...other, own: false } : null;
}

// 이 품목의 적용 값이 개정으로 달라진 나라들: [{ code, ko, from(바뀐 해), source, before, after }]. before와 after는 applied의 결과다
export function revised(book, pair) {
  const alike = (a, b) => ["direct", "indirect", "total", "own"].every((name) => a[name] === b[name]) && a.routes.join() === b.routes.join();
  return (book.changes || []).flatMap((change) => Object.keys(change.values).map((code) => {
    const [before, after] = [change.from - 1, change.from].map((year) => applied(book, code, pair, year));
    const country = book.countries.find((one) => one.code === code);
    return country && before && after && !alike(before, after) ? { code, ko: country.ko, from: change.from, source: change.source, before, after } : null;
  }).filter(Boolean));
}

// 표에 적힌 생산경로 가운데 그 품목의 벤치마크가 가르는 경로. 경로를 가르지 않는 품목은 ""
export function routeFor(good, routes) {
  const known = routesOf(good);
  return known.length ? routes.find((route) => known.includes(route)) || "" : "";
}

// 품목 하나를 모든 나라에 대해 셈한다. 인증서 수는 제품 1톤당이고, 제3국에서 지불한 탄소가격은 반영하지 않는다.
// 돌려주는 줄: { code, ko, en, own, direct, indirect, total, marked(마크업을 더한 값), markup, route, benchmark, certificates }
export function rows(book, eu, path, { good, choice = 0, year }) {
  const pair = good.defaults[choice] || good.defaults[0];
  const routed = routesOf(good).length > 0;
  const line = (country) => {
    const value = applied(book, country.code, pair, year);
    const route = value ? routeFor(good, value.routes) : "";
    if (!value || (routed && !route)) return null;   // 표의 생산경로로 벤치마크를 고를 수 없으면 셈하지 않는다
    const there = { row: { ...pair.row, direct: value.direct, indirect: value.indirect, total: value.total }, route,
      benchmark: eu.periods.map((span, index) => defaultBenchmarkAt(good, pair, { index, key: span.key }, route).value) };
    const now = estimate(eu, path, { good: { ...good, defaults: [there] }, choice: 0, mode: "default", year, tonnes: 1, price: 0 });
    return now && { ...country, own: value.own, direct: value.direct, indirect: value.indirect, total: value.total, markup: now.markup, marked: now.embedded, route, benchmark: now.benchmark, certificates: now.perTonne };
  };
  return { countries: book.countries.map(line).filter(Boolean), other: line(book.other) };
}

// 비교하는 값: 총배출 기본값(value)이나 제품 1톤당 인증서 수(certificates)
export const METRICS = { value: (row) => row.total, certificates: (row) => row.certificates };

const same = (a, b) => Math.abs(a - b) < 1e-9;

// 낮은 값부터. 값이 같으면 국문 이름의 차례
export function byValue(list, metric) {
  const pick = METRICS[metric];
  return [...list].sort((a, b) => (same(pick(a), pick(b)) ? a.ko.localeCompare(b.ko, "ko") : pick(a) - pick(b)));
}

// 자국의 값이 있는 나라들 가운데 낮은 쪽부터의 자리: { place, of, ties(같은 값인 다른 나라의 수) }. 자국의 값이 없으면 null
export function placeOf(list, code, metric) {
  const pick = METRICS[metric];
  const own = list.filter((row) => row.own);
  const mine = own.find((row) => row.code === code);
  if (!mine) return null;
  return { place: own.filter((row) => pick(row) < pick(mine) && !same(pick(row), pick(mine))).length + 1, of: own.length, ties: own.filter((row) => row !== mine && same(pick(row), pick(mine))).length };
}

// 기준 나라의 값과의 차이(%). 기준이 0이면 비율을 낼 수 없어 null
export function gap(row, base, metric) {
  const pick = METRICS[metric];
  return base && pick(base) > 0 ? (pick(row) / pick(base) - 1) * 100 : null;
}

// 비교 그림에 놓을 나라들의 부호: 모르는 부호와 겹친 것을 빼고, 기준 나라를 맨 앞에 둔다.
export function chosen(book, codes) {
  const known = new Set(book.countries.map((one) => one.code));
  return [HOME, ...new Set((codes || []).filter((code) => known.has(code) && code !== HOME))];
}
