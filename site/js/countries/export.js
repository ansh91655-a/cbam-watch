// 국가별 기본값을 내려받는 표의 줄들(CSV로 적기 전의 꼴). 수의 소수점은 마침표다. 화면 요소를 다루지 않는다(tests/test_countries.py가 node로 돌린다).
import { byValue } from "./compare.js";

const round = (value, digits = 5) => (value === null || value === undefined ? "" : Number(Number(value).toFixed(digits)));
const HEAD = ["cn_code", "goods", "country_code", "country", "country_ko", "table", "direct_tco2e_per_t", "indirect_tco2e_per_t", "total_tco2e_per_t", "import_year", "mark_up_percent",
  "total_with_mark_up", "production_route", "cbam_benchmark", "certificates_per_t"];

// found: compare.js의 rows가 돌려준 것
export function sheet(found, { good, text, year }) {
  const line = (row, table) => [good.code, text || good.text, row.code, row.en, row.ko, table, round(row.direct), round(row.indirect), round(row.total), year, row.markup, round(row.marked), row.route, round(row.benchmark), round(row.certificates)];
  return [HEAD, ...byValue(found.countries, "value").map((row) => line(row, row.own ? "country" : "other countries and territories")), ...(found.other ? [line(found.other, "other countries and territories")] : [])];
}
