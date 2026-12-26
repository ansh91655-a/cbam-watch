// 일정을 달력 파일(.ics, iCalendar RFC 5545)의 글로 만든다. 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_ics.py).
// 날짜만 있는 일정이라 모두 종일 일정으로 적는다. 같은 일정을 다시 받아 넣어도 겹치지 않도록 일정마다 늘 같은 번호(UID)를 쓴다.
const HOST = "cbam-watch";
const LINE = 75;          // 한 줄의 길이(바이트). 넘으면 접어서 다음 줄로 잇는다(RFC 5545 3.1)
const HOUR = 9;           // 알림을 울릴 때(그날 오전 9시)
const encoder = new TextEncoder();

// 글 속의 \ ; , 와 줄바꿈은 앞에 \를 붙여 적는다(3.3.11)
export const escapeText = (text) => String(text ?? "").replace(/\\/g, "\\\\").replace(/;/g, "\\;").replace(/,/g, "\\,").replace(/\r?\n/g, "\\n");

// 긴 줄을 접는다: 이어지는 줄은 빈칸 하나로 시작한다. 한글 한 글자의 중간에서 자르지 않는다.
export function fold(line) {
  const parts = [];
  let now = "";
  let size = 0;
  for (const letter of line) {
    const bytes = encoder.encode(letter).length;
    if (size + bytes > LINE) {
      parts.push(now);
      now = " ";
      size = 1;
    }
    now += letter;
    size += bytes;
  }
  return [...parts, now].join("\r\n");
}

const compact = (iso) => iso.replace(/-/g, "");

// 다음 날(종일 일정의 끝은 그날을 넣지 않는 날짜로 적는다)
export function nextDay(iso) {
  const day = new Date(`${iso}T00:00:00Z`);
  day.setUTCDate(day.getUTCDate() + 1);
  return day.toISOString().slice(0, 10);
}

const full = (event) => /^\d{4}-\d{2}-\d{2}$/.test(String(event.date));

// 알림의 때. 종일 일정은 그날 0시에 시작하므로, days일 전 오전 9시는 그보다 (days - 1)일 하고 15시간 앞이다("-P7D"로 적으면 한밤중에 울린다).
export const trigger = (days) => `-P${days > 1 ? `${days - 1}D` : ""}T${24 - HOUR}H`;

function entry(event, stamp, remind) {
  const lines = [
    "BEGIN:VEVENT",
    `UID:${event.id}-${compact(event.date)}@${HOST}`,
    `DTSTAMP:${stamp}`,
    `DTSTART;VALUE=DATE:${compact(event.date)}`,
    `DTEND;VALUE=DATE:${compact(nextDay(event.date))}`,
    `SUMMARY:${escapeText(event.title)}`,
    event.text ? `DESCRIPTION:${escapeText(event.text)}` : "",
    event.url ? `URL:${event.url}` : "",
    "TRANSP:TRANSPARENT",                 // 그날을 '바쁨'으로 잡지 않는다
  ];
  if (remind > 0) lines.push("BEGIN:VALARM", "ACTION:DISPLAY", `TRIGGER:${trigger(remind)}`, `DESCRIPTION:${escapeText(event.title)}`, "END:VALARM");
  return [...lines, "END:VEVENT"].filter(Boolean);
}

// events: [{ id, date("YYYY-MM-DD"), title, text, url }]. 날까지 적히지 않은 일정은 넣지 않는다.
// options: { name(달력의 이름), now(만든 때, Date), remind(며칠 전 오전 9시에 알릴지. 0이면 알리지 않는다) }
export function icsText(events, { name = "CBAM 일정", now = new Date(), remind = 0 } = {}) {
  const stamp = `${now.toISOString().slice(0, 19).replace(/[-:]/g, "")}Z`;
  const lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//CBAM Watch//Calendar//KO", "CALSCALE:GREGORIAN", "METHOD:PUBLISH", `X-WR-CALNAME:${escapeText(name)}`,
    ...events.filter(full).flatMap((event) => entry(event, stamp, remind)), "END:VCALENDAR"];
  return `${lines.map(fold).join("\r\n")}\r\n`;
}
