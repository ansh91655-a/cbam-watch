// 국가별 기본값 비교의 화면들이 함께 쓰는 말과 수의 꼴
import { fixed, tonnes } from "../../calc/numbers.js";
import { HOME, METRICS } from "../../countries/compare.js";
import { signed } from "../../ui/format.js";

export const UNIT = { value: "tCO2e/t", certificates: "개/t" };
export const METRIC_NAME = { value: "총배출 기본값", certificates: "제품 1톤당 인증서 수" };
export const shown = (row, metric) => (metric === "value" ? tonnes(METRICS.value(row)) : fixed(METRICS.certificates(row), 2));
export const homeOf = (found) => found.countries.find((row) => row.code === HOME) || null;
export const routeName = (eu, key) => ((eu.routes || []).find((one) => one.key === key) || { name: "" }).name;
// "태국은", "베냉은", "콜롬비아는": 끝 글자에 받침이 있으면 은, 없으면 는
export const topic = (word) => { const last = String(word).charCodeAt(String(word).length - 1) - 0xac00; return `${word}${last >= 0 && last < 11172 && last % 28 ? "은" : "는"}`; };
export const percentGap = (value) => (value === null ? "" : `${signed(value, Math.abs(value) >= 100 ? 0 : 1)}%`);
