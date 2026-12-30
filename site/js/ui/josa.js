// 앞말의 끝소리에 맞춰 붙이는 조사. 한글과 숫자로 끝나는 말만 다룬다(법령 번호는 끝자리의 소리를 따른다). 화면 요소를 다루지 않는다.
const DIGIT = { 0: 21, 1: 8, 3: 16, 6: 1, 7: 8, 8: 8 };   // 숫자의 끝소리(영, 일, 삼, 육, 칠, 팔)에 있는 받침의 번호. 나머지 숫자에는 받침이 없다
const RIEUL = 8;

function closing(word) {
  const last = String(word).trim().replace(/[)\]'’”"]+$/, "").slice(-1);
  if (/\d/.test(last)) return DIGIT[last] || 0;
  const code = last.charCodeAt(0) - 0xac00;
  return code >= 0 && code < 11172 ? code % 28 : 0;
}

// "태국은", "콜롬비아는"
export const topic = (word) => `${word}${closing(word) ? "은" : "는"}`;
// "이행규정 (EU) 2026/1740으로", "이행규정 (EU) 2026/2865로"(받침이 없거나 ㄹ이면 로)
export const withRo = (word) => { const end = closing(word); return `${word}${end && end !== RIEUL ? "으로" : "로"}`; };
