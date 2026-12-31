// 의견을 보내기 직전에 보던 화면. 의견에 그 화면의 이름과 주소를 붙여, 어느 내용에 관한 의견인지 알 수 있게 한다.
// 화면을 옮길 때마다 app.js가 적어 두고, 의견 화면(views/feedback.js)이 읽는다. 이 창의 기억에만 두고 저장하지 않는다.
const SKIP = new Set(["home", "feedback", "search", "design", "missing"]);  // 특정한 내용을 가리키지 않는 화면

let last = null;  // { name, hash }

export const tells = (view) => !SKIP.has(view);

export function note(view, name, hash) {
  if (view === "feedback") return;               // 의견 화면을 다시 그려도 앞서 보던 화면은 남는다
  last = tells(view) && name ? { name, hash } : null;
}

export const origin = () => last;
