// 영국 비용 추정에 넣은 조건과 담아 둔 추정을 이 탭에 남겨 두었다가(sessionStorage) 화면을 다시 열 때 되살린다.
// 값은 이 브라우저 탭에만 남고 서버로 가지 않는다. 남기지 못하거나 읽지 못해도 추정은 그대로 된다.
import { CUSTOM, quarters } from "../../ukcalc/compute.js";

const KEY = "cbam-ukcalc";
const VERSION = 1;
const RELIEF = ["effective", "headline", "free", "support", "covered", "rate"];

// 수를 넣는 칸의 값: 0 이상의 수이거나 빈 칸("")
const number = (value) => (typeof value === "number" && Number.isFinite(value) && value >= 0 ? value : "");
const oneOf = (value, allowed, fallback) => (allowed.includes(value) ? value : fallback);

// 조건을 남길 수 있는 꼴로 줄인다: 품목은 코드로 적는다.
export function pack(state) {
  return {
    code: state.good ? state.good.code : "", mode: state.mode, intensity: state.intensity, tonnes: state.tonnes, quarter: state.quarter, rate: state.rate,
    relief: { how: state.relief.how, entry: state.relief.entry, ...Object.fromEntries(RELIEF.map((key) => [key, state.relief[key]])) },
  };
}

// 남긴 꼴을 조건으로 되돌린다. 품목이 지금의 자료에 없으면 null. 값은 하나씩 꼴을 확인해, 깨진 값은 빈 칸이나 처음 값으로 둔다.
export function restore(saved, book) {
  const good = saved && typeof saved === "object" ? book.goods.find((one) => one.code === saved.code) || null : null;
  if (!good) return null;
  const known = quarters(book).map((row) => row.period);
  const relief = saved.relief || {};
  return {
    good, mode: oneOf(saved.mode, ["default", "actual"], "default"), intensity: number(saved.intensity), tonnes: number(saved.tonnes),
    quarter: oneOf(saved.quarter, [...known, CUSTOM], known[known.length - 1] || CUSTOM), rate: number(saved.rate),
    relief: { how: oneOf(relief.how, ["none", "production"], "none"), entry: oneOf(relief.entry, ["effective", "build"], "effective"), ...Object.fromEntries(RELIEF.map((key) => [key, number(relief[key])])) },
  };
}

// state: 지금 넣은 조건, basket: 담아 둔 추정들(pack으로 줄인 꼴)
export function remember(state, basket) {
  try { sessionStorage.setItem(KEY, JSON.stringify({ v: VERSION, now: pack(state), basket })); } catch (error) { /* 남기지 못해도 추정은 된다 */ }
}

// 남겨 둔 것: { state(되살린 조건, 없으면 null), basket(담아 둔 추정들 가운데 지금의 자료로 되살릴 수 있는 것) }
export function recall(book) {
  let saved = null;
  try { saved = JSON.parse(sessionStorage.getItem(KEY) || "null"); } catch (error) { saved = null; }
  if (!saved || saved.v !== VERSION) return { state: null, basket: [] };
  return { state: restore(saved.now, book), basket: (Array.isArray(saved.basket) ? saved.basket : []).filter((item) => restore(item, book)) };
}
