// 첫 신고 일정에서 고른 일정을 달력 파일의 일정으로 바꾼다(글을 만드는 것은 calendar/ics.js).
// 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_roadmap.py).

// 개인 달력에서도 무엇에 관한 일정인지 알 수 있게, 이름에 CBAM이 없으면 제도의 이름을 앞에 적는다
export const titleOf = (row) => (/CBAM/.test(row.title) || !row.scheme ? row.title : `[${row.scheme}] ${row.title}`);

// base: 사이트의 주소("https://…/"). 일정에는 할 일, 역할의 준비 사항, 대상, 근거와 사이트에서 그 일정이 있는 곳을 적는다.
export function calendarEvents(rows, base) {
  return rows.map((row) => {
    const url = new URL(row.href, base).href;
    return {
      id: row.id, date: row.date, title: titleOf(row), url,
      text: [row.text, row.note ? `${row.note.name}: ${row.note.text}` : "", row.who ? `대상: ${row.who}` : "", row.basis ? `근거: ${row.basis}` : "", url].filter(Boolean).join("\n"),
    };
  });
}

// 파일 이름: "CBAM-일정-신고인-수입자.ics"
export const fileName = (role) => `CBAM-일정-${String(role.name || role.key).replace(/[^0-9A-Za-z가-힣]+/g, "-").replace(/^-|-$/g, "")}.ics`;
