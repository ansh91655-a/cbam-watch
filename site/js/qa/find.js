// EU 공식 질의응답(#qa)에서 역할, 장, 부문과 찾는 말로 질문을 고른다. 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_qa.py).
//
// 주소의 뒷부분은 고른 것을 마침표로 이은 것이다: #qa-operator.s4.steel(제3국 사업자, 4장, 철강), #qa-q4-12(질문 하나).
// 역할(roles의 key), 장(s와 번호), 부문(sectors의 key), 질문(q와 번호)은 서로 겹치지 않아 차례와 상관없이 읽는다.

export const ALL = { role: "", section: "", sector: "", question: "" };

const every = (book) => (book.sections || []).flatMap((section) => section.items);

export function placeOf(arg, book) {
  const place = { ...ALL };
  for (const token of String(arg || "").split(".")) {
    if ((book.roles || []).some((one) => one.key === token)) place.role = token;
    else if ((book.sectors || []).some((one) => one.key === token)) place.sector = token;
    else if ((book.sections || []).some((one) => one.key === token)) place.section = token;
    else if (every(book).some((one) => `q${one.id}` === token)) place.question = token.slice(1);
  }
  return place;
}

export function hrefOf(place) {
  const tokens = place.question ? [`q${place.question}`] : [place.role, place.section, place.sector].filter(Boolean);
  return `#qa${tokens.length ? `-${tokens.join(".")}` : ""}`;
}

// 역할이 적히지 않은 질문은 누구에게나 관련되는 것이라 어느 역할을 골라도 보인다
export const concerns = (item, role) => !role || !(item.roles || []).length || item.roles.includes(role);

const squeeze = (text) => String(text || "").toLowerCase().replace(/\s+/g, "");
const wordsIn = (text) => String(text || "").split(/\s+/).map(squeeze).filter(Boolean);

// 찾는 말의 낱말이 모두 든 질문만. bodies는 {질문의 번호: 답의 전문}(아직 읽지 못했으면 질문과 줄인 답에서만 찾는다)
export function said(item, words, bodies = {}) {
  if (!words.length) return true;
  const text = squeeze([item.no, item.q, item.en, item.short, (item.later || {}).text, bodies[item.id]].filter(Boolean).join(" "));
  return words.every((word) => text.includes(word));
}

// 고른 부문과 찾는 말에 맞는 질문인지
const suits = (item, place, words, bodies) => (!place.sector || (item.sectors || []).includes(place.sector)) && said(item, words, bodies);

// 고른 것에 맞는 장과 질문: [{ ...장, items }]. 질문이 없는 장은 뺀다
export function pick(book, place, text = "", bodies = {}) {
  const words = wordsIn(text);
  return (book.sections || []).filter((section) => !place.section || section.key === place.section)
    .map((section) => ({ ...section, items: section.items.filter((item) => concerns(item, place.role) && suits(item, place, words, bodies)) }))
    .filter((section) => section.items.length);
}

export const sizeOf = (sections) => sections.reduce((sum, section) => sum + section.items.length, 0);

// 역할과 장의 표: 줄은 장, 칸은 [전체, 역할마다]의 질문 수(고른 부문과 찾는 말에 맞는 것만). most는 가장 큰 칸(바탕의 짙기를 정하는 데 쓴다)
export function matrix(book, place = ALL, text = "", bodies = {}) {
  const words = wordsIn(text);
  const columns = [{ key: "", name: "전체" }, ...(book.roles || [])];
  const rows = (book.sections || []).map((section) => ({ key: section.key, name: section.name,
    cells: columns.map((column) => section.items.filter((item) => concerns(item, column.key) && suits(item, place, words, bodies)).length) }));
  const total = columns.map((column, at) => rows.reduce((sum, row) => sum + row.cells[at], 0));
  return { columns, rows, total, most: Math.max(1, ...rows.flatMap((row) => row.cells)) };
}

// 아무것도 고르지 않았을 때 보여 줄 질문들(book.first의 차례대로)
export function starters(book) {
  const byId = new Map(every(book).map((item) => [item.id, item]));
  return (book.first || []).map((id) => byId.get(id)).filter(Boolean);
}
