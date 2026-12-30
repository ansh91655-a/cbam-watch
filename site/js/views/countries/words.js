// 국가별 기본값 비교의 화면들이 함께 쓰는 말과 수의 꼴
import { fixed, tonnes } from "../../calc/numbers.js";
import { HOME, METRICS } from "../../countries/compare.js";
import { signed } from "../../ui/format.js";

export { topic } from "../../ui/josa.js";

export const UNIT = { value: "tCO2e/t", certificates: "개/t" };
export const METRIC_NAME = { value: "총배출 기본값", certificates: "제품 1톤당 인증서 수" };
export const shown = (row, metric) => (metric === "value" ? tonnes(METRICS.value(row)) : fixed(METRICS.certificates(row), 2));
export const homeOf = (found) => found.countries.find((row) => row.code === HOME) || null;
export const routeName = (eu, key) => ((eu.routes || []).find((one) => one.key === key) || { name: "" }).name;
export const percentGap = (value) => (value === null ? "" : `${signed(value, Math.abs(value) >= 100 ? 0 : 1)}%`);
