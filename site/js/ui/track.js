// 단계를 이은 막대로 보여 준다(첫 화면의 규제 진행 상황). 지나온 칸은 차 있고 지금 칸은 금색이다. 단계의 이름이 필요한 자리에서는 ui/stepper.js를 쓴다.
import { h } from "./dom.js";

export function track(path, at) {
  return h("span", { class: "track", role: "img", "aria-label": `${path.length}단계 중 ${at + 1}단계` }, path.map((name, index) =>
    h("i", { "data-state": index < at ? "done" : index === at ? "now" : "todo", style: `--k:${index}`, title: name })));
}
