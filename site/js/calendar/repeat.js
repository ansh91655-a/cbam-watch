// 돌아오는 의무의 표시(의무 일정의 repeat): 해마다("year"), 분기마다("quarter"). 한 번뿐인 의무는 빈 글이다.
// 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_prepare.py).
const NAMES = { year: "매년", quarter: "매 분기" };

export const repeatName = (duty) => NAMES[(duty || {}).repeat] || "";
