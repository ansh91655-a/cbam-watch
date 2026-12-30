// 해설서의 근거 문장: '근거 문장 보기'를 누르면 근거로 댄 규정 원문의 문단을 그 절 아래에 펼친다. 영문에서 근거로 댄 대목을 표시하고 국문 번역을 함께 놓는다.
// 자료는 장마다의 파일 하나이고 누를 때 처음 받는다(data.passages, tools/publish/passages.py). 받지 못하면 그렇게 알리고, 다시 누르면 다시 받는다.
import * as data from "../../data.js";
import { empty, h } from "../../ui/dom.js";

const SHOW = "근거 문장 보기";
const HIDE = "근거 문장 닫기";

// 글을 표시할 자리에서 나눈다: [{ text, on }]. 자리는 글자의 수로 센 것이다(식에 쓰는 𝑆 같은 글자는 자바스크립트의 글에서 두 칸이라, 글자로 펼쳐서 자른다)
export function pieces(text, marks) {
  const chars = [...text];
  const cut = (start, end) => chars.slice(start, end).join("");
  const found = [];
  let rest = 0;
  for (const [start, end] of marks || []) {
    if (start > rest) found.push({ text: cut(rest, start), on: false });
    found.push({ text: cut(start, end), on: true });
    rest = end;
  }
  if (rest < chars.length) found.push({ text: cut(rest), on: false });
  return found;
}

const english = (row) => h("p", { class: "psg-en", lang: "en" }, pieces(row.en, row.marks).map((one) => (one.on ? h("mark", { text: one.text }) : h("span", { text: one.text }))));

// 같은 조문의 문단은 한 묶음으로 놓고 이름을 한 번만 적는다
function groups(rows) {
  const found = [];
  for (const row of rows) {
    const last = found[found.length - 1];
    if (last && last.act === row.act && last.part === row.part) last.rows.push(row);
    else found.push({ act: row.act, part: row.part, label: row.label, rows: [row] });
  }
  return found;
}

function sheet(rows) {
  return groups(rows).map((group) => h("section", { class: "psg-group" }, [
    h("h4", { text: group.label }),
    h("ul", { class: "psg-list" }, group.rows.map((row) => h("li", {}, [
      english(row),
      row.ko ? h("p", { class: "psg-ko", text: row.ko }) : null,
      h("p", { class: "psg-way" }, h("a", { href: `#law-${row.act}.${row.part}.${row.at}`, "aria-label": `${row.label}의 이 문단을 원문에서 보기`, text: "원문에서 이 문단 보기" })),
    ]))),
  ]));
}

// 펼치는 단추와 펼칠 자리. count는 그 절의 근거 문장 수(없으면 null을 돌려준다). name은 요소의 이름에 쓴다.
export function passageBox(chapterId, sectionId, count, name) {
  if (!count) return null;
  const id = `hb-psg-${name}`;
  const box = h("div", { class: "psg", id, hidden: true });
  const word = h("span", { text: SHOW });
  const button = h("button", { type: "button", class: "linklike psg-open", "data-fold": "", "aria-expanded": "false", "aria-controls": id }, [word, h("span", { class: "count", text: ` ${count}개` })]);
  let filled = false;
  button.addEventListener("click", async () => {
    const open = box.hidden;
    box.hidden = !open;
    button.setAttribute("aria-expanded", String(open));
    word.textContent = open ? HIDE : SHOW;
    if (!open || filled) return;
    box.replaceChildren(h("p", { class: "psg-note", role: "status", text: "근거 문장을 불러오는 중입니다." }));
    const rows = (await data.passages(chapterId))[sectionId] || [];
    filled = rows.length > 0;
    box.replaceChildren(...(filled ? [
      ...sheet(rows),
      h("p", { class: "psg-note", text: "표시한 부분이 이 절의 근거입니다. 국문은 이 사이트의 비공식 번역입니다." }),
    ] : [empty("근거 문장을 불러오지 못했습니다. 닫았다가 다시 열어 주세요.")]));
  });
  return { button, box };
}
