// 품목명으로 품목 코드 찾기. 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_cn_korean.py). 이름을 견주는 규칙은 words.js에 있다.
// 자료(data/cn.json)의 heads는 4자리 코드마다의 이름과 업계에서 부르는 말, 목록의 줄마다 있는 ko는 국문 품목명, text는 영문 원문이다.
import { digits, laterVerdict, verdict } from "./match.js";
import { spaced } from "./names.js";
import { isTrade, rank, shorter, wordsOf } from "./words.js";

export const LIMIT = 12;  // 한 번에 보여 주는 줄 수
const LIVE = ["in", "part", "mixed"];
const CODE = /^\s*(?:(?:cn|hsk?|ex|code|코드|품목번호|세번)[\s.:]*)*\d{4}|\d{6}/i;   // 코드로 시작하거나("7318 볼트"), 어디에든 여섯 자리 이상의 코드가 있다("볼트 73181535")

// 코드가 아니라 이름을 넣은 것인지: 코드가 들어 있지 않고 글자가 있을 때("알루미늄 6061 봉"은 이름이다)
export const asksByName = (text) => !CODE.test(String(text || "")) && wordsOf(text).some((word) => /[a-z가-힣]/.test(word));

// 품목명으로 찾은 코드의 주소. 8자리에 이르지 않은 코드에는 찾던 말을 이어 적어(#cn-7318-너트), 그 아래의 품목 가운데 이름이 맞는 것이 먼저 나오게 한다
export const codeHref = (code, word = "") => `#cn-${code}${word && code.length < 8 ? `-${encodeURIComponent(word.trim())}` : ""}`;

// 넣은 것을 찾아 보여 주는 주소: 품목명이면 #cn-볼트, 코드이면 #cn-7318. word: 그 코드를 찾아온 품목명
export const hrefFor = (text, word = "") => (asksByName(text) ? `#cn-${encodeURIComponent(String(text).trim())}` : codeHref(digits(text), word));

// 주소로 받은 것을 나눈다: "7318-너트" → { text: "7318", word: "너트" }, "볼트" → { text: "볼트", word: "" }
export function asked(arg) {
  let text = String(arg || "");
  try { text = decodeURIComponent(text); } catch (error) { /* 풀 수 없으면 그대로 둔다 */ }
  const [, code, word] = /^(\d{4,7})-(.+)$/.exec(text) || [];
  if (code && asksByName(word)) return { text: spaced(code), word };
  return { text: asksByName(text) ? text : spaced(digits(text)), word: "" };
}

// 그 코드가 지금 대상인지, 아니면 확대 개정안에 있는지: { state(js/cn/match.js의 판정), later }
export function standing(code, book) {
  const now = verdict(code, book.current || []);
  if (LIVE.includes(now.state)) return { state: now.state, later: false };
  return { state: now.state, later: LIVE.includes(laterVerdict(code, book.proposed || []).state) };
}

// 찾은 품목들: [{ code(숫자만), shown, ko, text, head(4자리 코드인지), state, later }]. 지금 대상인 것을 앞에, 그 안에서는 이름이 잘 맞는 것을 앞에 둔다.
// 대상에서 제외한 품목(페로실리콘 등)도 그 코드로 함께 찾는다.
export function findGoods(text, book) {
  const words = wordsOf(text);
  if (!words.length) return [];
  const found = new Map();
  const add = (code, row) => { if (!found.has(row.shown)) found.set(row.shown, { code, ...row, ...standing(code, book) }); };
  for (const head of book.heads || []) {
    const at = isTrade(words, head.words) ? 0 : rank(words, head.name, head.words);
    if (at >= 0) add(head.code, { shown: head.code, ko: head.name, text: "", head: true, rank: at });
  }
  const lines = [...(book.current || []), ...(book.proposed || []), ...(book.current || []).flatMap((entry) => entry.except || [])];
  for (const entry of lines) {
    if (entry.codes[0].length < 4) continue;   // 류(두 자리) 전체를 적은 줄은 코드로 열 수 없다. 그 아래의 4자리 코드가 대신 나온다
    const at = rank(words, `${entry.ko || ""}|${entry.text}`);
    if (at >= 0) add(entry.codes[0], { shown: entry.shown, ko: entry.ko || "", text: entry.text, head: false, rank: at });
  }
  const order = (row) => (LIVE.includes(row.state) ? 0 : row.later ? 100 : 200) + row.rank * 2 + (row.head ? 0 : 1);
  return [...found.values()].sort((a, b) => order(a) - order(b) || a.code.localeCompare(b.code));
}

// 이름이 맞는 품목이 없을 때 대신 찾을 말(없으면 "")
export const instead = (text, book) => shorter(text, (book.heads || []).flatMap((head) => head.words || []));
