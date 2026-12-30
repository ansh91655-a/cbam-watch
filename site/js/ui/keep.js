// 고른 보기 방식 같은 짧은 값 하나를 이 브라우저에 기억한다. 사이트로 보내지 않는다.
// 저장소를 쓸 수 없는 환경(사생활 보호 창 등)에서는 창을 닫을 때까지만 기억한다. 저장소를 넘겨받으므로 node로 시험한다(tests/test_keep.py).
const held = new Map();   // 저장소에 적지 못한 때를 위해 함께 들고 있는 값

export function browserStorage() {
  try { return window.localStorage; } catch (error) { return null; }
}

export function recall(key, storage = browserStorage()) {
  try { return storage.getItem(key) || held.get(key) || ""; } catch (error) { return held.get(key) || ""; }
}

export function remember(key, value, storage = browserStorage()) {
  held.set(key, value);
  try { storage.setItem(key, value); } catch (error) { /* 적지 못해도 들고 있는 값이 있다 */ }
}
