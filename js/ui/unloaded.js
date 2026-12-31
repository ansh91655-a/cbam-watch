// 자료를 받지 못했을 때의 안내. 자료가 없는 것과 가려 말한다: 없다고 적으면 있는 소식도 없는 것으로 읽힌다.
// '다시 불러오기'는 지금 주소로 가는 링크이고, 같은 주소를 누르면 화면을 다시 그린다(router.js). 받지 못한 자료는 그때 다시 받는다(data.js).
import { empty, h } from "./dom.js";

export function unloaded(what) {
  return h("div", { class: "stack" }, [
    empty(`${what} 불러오지 못했습니다. 잠시 후 다시 시도해 주세요.`),
    h("p", {}, h("a", { class: "btn", href: window.location.hash || "#home", text: "다시 불러오기" })),
  ]);
}
