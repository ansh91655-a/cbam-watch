// 자리를 재어 그리는 그림(관계도, 막대)은 종이의 너비에 맞춰 다시 그려야 한다. 인쇄하기 직전에 너비를 정해 다시 그리고, 끝나면 되돌린다.
const PAPER = 624;    // 종이에 놓을 때의 그림 너비(px). 옆 여백이 있는 판(부문별 정보) 안에도 들어가고, 그림이 가로로 놓이는 너비(620px)보다는 넓다
const live = new Map();

function each(act) {
  for (const [node, redraw] of live) {
    if (node.isConnected) act(node, redraw);
    else live.delete(node);   // 화면을 옮겨 떨어져 나간 그림
  }
}

if (typeof window !== "undefined") {
  window.addEventListener("beforeprint", () => each((node, redraw) => { node.style.width = `${PAPER}px`; redraw(); }));
  window.addEventListener("afterprint", () => each((node, redraw) => { node.style.removeProperty("width"); redraw(); }));
}

export function onPrint(node, redraw) {
  live.set(node, redraw);
}
