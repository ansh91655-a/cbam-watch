// 소식의 종류를 적을지. 주제 이름에 이미 들어 있는 종류("입법 동향"의 "입법")와 아무것도 알려 주지 않는 종류("소식")는 되풀이하지 않는다.
// 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_kind.py).
export function kindLabel(kind, topicName) {
  const text = String(kind || "").trim();
  return !text || text === "소식" || String(topicName || "").includes(text) ? "" : text;
}
