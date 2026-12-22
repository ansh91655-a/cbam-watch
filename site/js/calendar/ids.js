// 일정의 번호와, 일정 화면에서 그 일정이 있는 곳의 주소. 검색, 첫 화면, 첫 신고 일정이 이 번호로 일정을 가리킨다.
// 화면 요소를 다루지 않으므로 node로 시험한다.

export function eventId(event) {
  return `ev-${String(event.date)}-${Math.abs([...String(event.title)].reduce((sum, char) => (sum * 31 + char.codePointAt(0)) % 1000003, 7))}`;
}

// 일정 화면에서 그 일정이 있는 곳
export const eventHref = (event) => `#calendar-${String(event.date).slice(0, 4)}.${eventId(event)}`;
