// 보낼 의견의 글: 종류, 메일의 제목과 본문, 메일 쓰기로 가는 링크. 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_feedback.py).
// 제목 앞에 정해 둔 꼬리표를 붙여, 받은 편지함에서 의견 메일만 골라 찾을 수 있게 한다.
export const SUBJECT_TAG = "[CBAM 규제동향 의견]";

// code는 주소의 값이다(#feedback-error). hint는 고른 종류에 맞춰 내용 칸에 흐리게 보이는 글
export const KINDS = [
  { code: "error", name: "잘못된 내용", icon: "alert", about: "사실, 수치, 날짜, 번역의 오류",
    hint: "잘못된 부분과 수정할 내용을 입력해 주세요. 확인할 수 있는 원문의 조문이나 링크가 있으면 함께 적어 주세요." },
  { code: "source", name: "누락된 소식·자료", icon: "news", about: "실리지 않은 소식, 공고, 매뉴얼",
    hint: "소식이나 자료의 제목과 링크를 입력해 주세요." },
  { code: "idea", name: "기능·화면 개선", icon: "idea", about: "불편한 점, 필요한 기능",
    hint: "이용하면서 불편했던 점이나 필요한 기능을 입력해 주세요." },
  { code: "etc", name: "기타 의견", icon: "chat", about: "그 밖의 의견", hint: "의견을 입력해 주세요." },
];
export const kindOf = (code) => KINDS.find((kind) => kind.code === code) || KINDS[0];

// 링크에 글을 담을 수 있는 길이. 윈도의 메일 앱은 주소가 2천 글자쯤을 넘으면 열지 않거나 글을 자르고, Gmail도 너무 긴 주소는 거절한다.
// 국문은 한 글자가 아홉 글자로 바뀌므로 2백 자만 적어도 넘을 수 있다. 넘으면 글을 복사해 두고 본문에는 붙여넣으라는 글만 담는다.
export const LIMITS = { mail: 1900, gmail: 6000 };
export const PASTE = "(복사된 의견을 이 줄에 붙여넣어 주세요)";

export const subject = (kind) => `${SUBJECT_TAG} ${kind.name}`;

// from은 관련 화면이다: { name, url }. 없으면 의견만 싣는다
export function body(text, from) {
  const lines = [String(text || "").trim()];
  if (from) lines.push("", `관련 화면: ${from.name}`, from.url);
  return lines.join("\n");
}

const packed = (values) => Object.entries(values).map(([key, value]) => `${key}=${encodeURIComponent(value)}`).join("&");
// 메일의 줄바꿈은 CRLF다(RFC 6068). 그대로 두면 줄이 붙는 메일 앱이 있다
const mailto = (address, title, text) => `mailto:${address}?${packed({ subject: title, body: text.replace(/\n/g, "\r\n") })}`;
const gmail = (address, title, text) => `https://mail.google.com/mail/?${packed({ view: "cm", fs: "1", to: address, su: title, body: text })}`;

// 메일 앱과 Gmail로 가는 링크. long이 참이면 글이 길어 링크에 다 담지 못했다는 뜻이다(누를 때 글을 복사해 둔다)
export function links(address, kind, text, from) {
  const [title, whole] = [subject(kind), body(text, from)];
  const fit = (make, limit) => {
    const href = make(address, title, whole);
    return href.length <= limit ? { href, long: false } : { href: make(address, title, body(PASTE, from)), long: true };
  };
  return { mail: fit(mailto, LIMITS.mail), gmail: fit(gmail, LIMITS.gmail) };
}

// '내용 복사'가 담는 글: 제목과 본문
export const plain = (kind, text, from) => `${subject(kind)}\n\n${body(text, from)}`;
