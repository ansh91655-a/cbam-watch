// 돌아오는 의무의 표시(의무 일정의 repeat): 해마다("year"), 분기마다("quarter"). 한 번뿐인 의무는 빈 글이다.
// 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_prepare.py).
const NAMES = { year: "매년", quarter: "매 분기" };

export const repeatName = (duty) => NAMES[(duty || {}).repeat] || "";

// 앞에 적은 일정과 설명이 같은 것(분기마다 돌아오는 기준일)은 설명을 되풀이하지 않고 앞의 일정의 이름을 적는다: Map(일정의 id → 앞의 일정의 이름)
// rows: 화면에 놓이는 차례의 [{ id, title, text }]
export function sameText(rows) {
  const told = new Map();
  const found = new Map();
  for (const row of rows) {
    if (!row.text) continue;
    if (told.has(row.text)) found.set(row.id, told.get(row.text)); else told.set(row.text, row.title);
  }
  return found;
}

export const seeAbove = (title) => `앞의 '${title}' 설명을 참고해 주세요.`;
