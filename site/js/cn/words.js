// 품목명으로 찾는 규칙. 품목 코드 조회, 비용 추정(EU, 영국), 부문별 표가 함께 쓴다. 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_cn_words.py).
// 이름(name)은 국문 품목명과 영문 원문을 |로 이은 글, 업계에서 부르는 말(trade)은 낱말의 목록이다.

// 흔히 달리 적는 표기를 한 가지로 맞춘다(찾는 말과 이름에 똑같이 쓴다)
const SPELLINGS = [
  [/(^|[^a-z])(?:sus|sts)[\s-]?\d*[a-z]?(?![a-z])/g, "$1스테인리스 "],
  [/스테인레스|스텐레스|스테인래스|스텐리스/g, "스테인리스"], [/(^|[^텅])스텐/g, "$1스테인리스"],
  [/플렌지/g, "플랜지"], [/알미늄/g, "알루미늄"], [/칼라강판/g, "컬러강판"], [/엘레베이터/g, "엘리베이터"], [/콘베이어|콘베어/g, "컨베이어"],
  [/에이치빔/g, "h빔"], [/망간/g, "망가니즈"], [/모타/g, "모터"],
];

const spell = (text) => SPELLINGS.reduce((now, [from, to]) => now.replace(from, to), String(text || "").toLowerCase());

// 견주기 좋게: 소문자로 적고 표기를 맞춘 뒤, 빈칸과 가운뎃점과 붙임표를 뺀다("열연 강판"과 "열연강판"을 같게 본다)
export const plain = (text) => spell(text).replace(/[\s·\-,]/g, "");

// 찾는 말의 낱말들. 한글은 한 글자부터("못", "관"), 그 밖에는 두 글자부터 본다. 숫자만 있는 것("6061")은 이름이 아니므로 뺀다
export function wordsOf(text) {
  return spell(text).split(/[\s·,]+/).map(plain).filter((word) => !/^[\d.]+$/.test(word) && (/[가-힣]/.test(word) || word.length >= 2));
}

// 이름에서 "…제외", "… 외의"라고 적은 부분을 뺀다. 빼는 품목의 이름으로 그 줄이 나오지 않게 한다("자물쇠"로 "경첩(자물쇠 제외)"가 나오지 않는다)
export const kept = (name) => String(name || "").replace(/[^(,|]*제외(?:한다)?(?=[),|]|$)/g, "").replace(/[^\s(,|]+ 외의(?=\s)/g, "")
  .replace(/\((?:excl\.|excluding|other than)[^)]*\)/gi, "");
const bare = (name) => name.replace(/\([^)]*\)?/g, "");   // 괄호 안의 풀이를 뺀 이름

const LATIN_SHORT = /^[a-z]{2,3}$/;      // DRI, NPK, STS처럼 짧은 영문은 따로 선 낱말일 때만 맞는 것으로 본다("three"의 hr은 아니다)
const ONE_SYLLABLE = /^[가-힣]$/;         // "박", "관"처럼 한 글자인 말은 낱말의 끝에 있을 때만("알루미늄의 박"은 맞고 "박스"는 아니다)
const PARTICLE = /(?:이나|과|와|의|을|를|나)$/;

function inside(raw, word) {
  if (LATIN_SHORT.test(word)) return new RegExp(`(?:^|[^a-z])${word}(?:[^a-z]|$)`).test(spell(raw));
  if (ONE_SYLLABLE.test(word)) return spell(raw).split(/[\s·,()|]+/).some((one) => one === word || one.replace(PARTICLE, "").endsWith(word));
  const hay = plain(raw);
  return (word.includes("비합금") ? hay : hay.replaceAll("비합금강", "비|합|금강")).includes(word);   // "합금강"으로 "비합금강"이 나오지 않게 한다
}

// 업계에서 부르는 말과 꼭 같은 것인지
export const isTrade = (words, trade) => (trade || []).some((one) => plain(one) === words.join(""));

// 얼마나 잘 맞는지: 0 이름의 첫머리가 맞는다, 1 이름에 들어 있다, 2 업계에서 부르는 말과 꼭 같다, 3 그 말의 첫머리가 맞는다, 4 이름의 괄호 안에만 있다, 5 그 말에 들어 있다, -1 맞지 않는다
export function rank(words, name, trade = []) {
  if (!words.length) return -1;
  const own = kept(name), lead = bare(own), said = trade.map(kept);
  const all = (test) => words.every(test);
  if (all((word) => inside(lead, word))) return `|${plain(lead)}`.includes(`|${words[0]}`) ? 0 : 1;
  if (isTrade(words, trade)) return 2;
  if (all((word) => inside(lead, word) || said.some((one) => plain(one).startsWith(word)))) return 3;
  if (all((word) => inside(own, word))) return 4;
  return all((word) => inside(own, word) || said.some((one) => inside(one, word))) ? 5 : -1;
}

// 맞는 줄만 잘 맞는 차례로(같으면 본디의 차례로). say(줄)은 { name, trade }를 돌려준다
export function nearest(rows, words, say) {
  return rows.map((row, at) => ({ row, at, near: rank(words, say(row).name, say(row).trade) })).filter((one) => one.near >= 0)
    .sort((a, b) => a.near - b.near || a.at - b.at).map((one) => one.row);
}

// 맞는 이름이 없을 때 대신 찾을 말: 넣은 말의 끝에 든 가장 긴 업계 용어("육각볼트" → "볼트", "브레이크 패드" → "브레이크"). 없으면 ""
export function shorter(text, trades) {
  const words = wordsOf(text);
  for (const word of [...words].reverse()) {
    const fit = trades.filter((one) => { const short = plain(one); return short.length >= 2 && word.endsWith(short) && (short !== word || words.length > 1); });
    if (fit.length) return fit.reduce((a, b) => (plain(b).length > plain(a).length ? b : a));
  }
  return "";
}
