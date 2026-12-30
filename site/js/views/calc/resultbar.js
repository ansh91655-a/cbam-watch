// 비용 추정의 결과 줄: 결과가 아직 화면 아래에 있는 동안 인증서 수와 비용을 화면의 맨 아래에 붙여 둔다. 물량이나 조건을 고치면서 값을 바로 본다.
// EU와 영국의 비용 추정이 함께 쓴다. 결과가 보이면(넓은 화면에서는 입력 칸 옆에 놓인다) 숨는다.
// 값이 바뀐 것은 화면의 상태 줄(role=status)이 따로 알리므로 이 줄은 화면 낭독기에 알리지 않는다.
import { fill, h } from "../../ui/dom.js";

const ABOVE = 100000;   // 화면의 위로 넓혀 보는 길이(px)
const SEEN = 96;   // 결과가 이만큼 화면에 들어오면 숨긴다(px)

// out: 결과가 놓이는 자리. 돌려주는 것: { node, say([[이름, 값], …] 또는 결과가 없으면 null) }
export function resultBar(out) {
  const values = h("dl", { class: "result-bar-values" });
  const node = h("div", { class: "result-bar", hidden: "" }, h("div", { class: "result-bar-in" }, [
    values,
    h("button", { type: "button", class: "btn", text: "결과 보기", onclick: () => { out.scrollIntoView({ block: "start" }); out.focus({ preventScroll: true }); } }),
  ]));
  out.tabIndex = -1;   // '결과 보기'를 누르면 초점도 결과로 옮긴다
  let below = false, ready = false;
  const turn = () => { node.hidden = !(below && ready); };
  if ("IntersectionObserver" in window) {
    // 화면의 위쪽으로는 끝없이 넓혀 본다: 결과를 지나쳐 내려간 때에도 '보인 것'으로 치므로, 맨 위로 단숨에 돌아와도 바뀐 것을 안다
    new IntersectionObserver((entries) => {
      below = !entries[entries.length - 1].isIntersecting;
      turn();
    }, { rootMargin: `${ABOVE}px 0px -${SEEN}px 0px` }).observe(out);
  }
  return { node, say(rows) {
    ready = Boolean(rows);
    if (rows) fill(values, ...rows.map(([name, value]) => h("div", {}, [h("dt", { text: name }), h("dd", { text: value })])));
    turn();
  } };
}
