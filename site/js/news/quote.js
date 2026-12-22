// 소식의 원문 발췌. tools/publish/quotes가 제목, 문장, 목록, 표로 나누어 둔 것(item.quote)을 그린다.
// 소식 화면(views/item.js)과 소식 카드(ui/card.js)가 같이 쓴다. 값은 글이거나 [국문, 원문]이다.
import { h, safeLink, table } from "../ui/dom.js";
import { stackable } from "../ui/stack.js";

const HANGUL = /[가-힣]/;
const NUMBERED = /^\d+\.\s/;
const DATE = /^\d{4}-\d{2}-\d{2}$/;

const lang = (text) => (HANGUL.test(text) ? null : "en");

// 글 하나. 두 말로 적은 것은 국문을 앞에 두고 원문을 작게 붙인다. 주소는 링크로 만든다.
function value(text) {
  if (Array.isArray(text)) return [h("span", { lang: lang(text[0]), text: text[0] }), h("small", { lang: lang(text[1]), text: text[1] })];
  const link = /^https?:\/\/\S+$/.test(text) ? safeLink(text, text.replace(/^https?:\/\/(www\.)?/, "").replace(/\/$/, "")) : null;
  return link || h("span", { lang: lang(text), text });
}

function facts(rows) {
  return h("dl", { class: "quote-facts" }, rows.map(([name, text]) => h("div", {}, [h("dt", {}, value(name)), h("dd", {}, value(text))])));
}

// 문장과 소제목은 차례대로, 이어진 목록의 줄은 한 목록으로 묶는다
function prose(parts) {
  const nodes = [];
  let list = null;
  for (const { kind, text } of parts) {
    if (kind !== "li") {
      list = null;
      nodes.push(h("p", { class: kind === "h" ? "quote-head" : null }, value(text)));
      continue;
    }
    if (!list) {
      list = h("ul", {});
      nodes.push(list);
    }
    const own = NUMBERED.test(Array.isArray(text) ? text[0] : text);  // 원문의 번호가 있으면 점을 찍지 않는다
    list.append(h("li", { class: own ? "own-mark" : null }, value(text)));
  }
  return nodes;
}

// 좁은 화면에서 표를 보이는 법은 칸의 수로 정한다: 둘이면 그대로, 셋과 넷은 줄마다 한 칸으로 쌓고, 다섯이면 첫 칸을 붙박아 옆으로 넘긴다.
const PLAIN_MAX = 2, STACK_MAX = 4;

function sheet({ head, rows }, name) {
  const names = head.map((cell) => (Array.isArray(cell) ? cell[0] : cell));
  const body = rows.map((row) => h("tr", {}, row.map((cell, at) =>
    h("td", { "data-answer": /^(No|N\/A)$/.test(cell) ? "no" : (/^Yes\b/.test(cell) ? "yes" : null), class: [at === 0 ? "quote-key" : "", DATE.test(cell) ? "quote-date" : ""].join(" ").trim() || null }, cell === "" ? [] : value(cell)))));
  const wrap = table(names.map((text) => ({ text })), body, name);
  wrap.classList.add("quote-table");
  if (head.length > STACK_MAX) wrap.classList.add("quote-matrix");
  else if (head.length > PLAIN_MAX) stackable(wrap);
  // 머리글에도 원문의 말을 작게 붙인다
  wrap.querySelectorAll("th").forEach((node, at) => {
    if (Array.isArray(head[at])) node.append(h("small", { lang: "en", text: head[at][1] }));
  });
  return wrap;
}

const hasSentences = (quote) => (quote.parts || []).some((part) => part.kind === "p");

// 문장이 있으면 발췌, 표나 기록만 옮긴 것이면 원문 정보라고 부른다
export function quoteName(quote) {
  return hasSentences(quote) ? "원문 발췌" : "원문 정보";
}

export function quoteNote(quote) {
  return hasSentences(quote) ? "요약의 근거가 된 원문의 해당 부분입니다." : "요약의 근거가 된 원문의 항목을 옮겼습니다.";
}

export function quoteBody(item) {
  const { title, facts: rows = [], parts = [], table: data, note } = item.quote;
  return h("blockquote", { class: "quote", cite: item.link || null }, [
    title ? h("p", { class: "quote-title", lang: lang(title), text: title }) : null,
    rows.length ? facts(rows) : null,
    ...(data && !hasSentences(item.quote) ? [sheet(data, title), ...prose(parts)] : [...prose(parts), data ? sheet(data, title) : null]),
    note ? h("p", { class: "quote-note", text: note }) : null,
  ]);
}
