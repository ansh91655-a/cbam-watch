// 용어집에서 찾기: 넣은 말과 고른 분류로 거른다. 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_terms_view.py).

// 말마다 영문, 약어, 국문, 다른 표기, 설명 가운데 어디에든 있으면 맞는 것으로 본다. 분류를 주지 않으면 모든 분류에서 찾는다.
export function find(terms, text = "", category = "") {
  const words = String(text).toLowerCase().split(/\s+/).filter(Boolean);
  return (terms || []).filter((term) => {
    if (category && term.category !== category) return false;
    const haystack = `${term.en} ${term.abbr} ${term.ko} ${term.alt || ""} ${term.note || ""}`.toLowerCase();
    return words.every((word) => haystack.includes(word));
  });
}

// 분류와 그 건수: [{ name, size }]. 용어집에 적힌 차례대로다.
export function categories(terms) {
  const sizes = new Map();
  for (const term of terms || []) if (term.category) sizes.set(term.category, (sizes.get(term.category) || 0) + 1);
  return [...sizes].map(([name, size]) => ({ name, size }));
}

const LONG = 24;   // 이보다 긴 국문 표기(표준의 이름 등)는 그대로 찾아도 나오지 않으므로 영문 표기로 찾는다
const bare = (text) => String(text || "").replace(/\([^)]*\)/g, "").trim();

// 그 용어가 쓰인 곳을 사이트 검색으로 찾을 때 넣을 말(괄호 안의 풀이는 뗀다). 없으면 빈 글
export function searchWord(term) {
  const ko = bare(term.ko);
  return ko && ko.length <= LONG ? ko : bare(term.en).split(" / ")[0].trim();
}
