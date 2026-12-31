// 품목 코드나 품목명으로 CBAM 대상인지 바로 확인하러 가는 칸(첫 화면의 바로가기 아래)
import { hrefFor } from "../../cn/find.js";
import { h } from "../../ui/dom.js";
import { icon } from "../../ui/icons.js";

export function lookupBar() {
  const input = h("input", { type: "search", autocomplete: "off", placeholder: "예: 7318 15 또는 볼트", "aria-label": "CN 코드 또는 품목명" });
  return h("section", { class: "cn-bar", "aria-label": "품목 코드 조회" }, [
    h("div", { class: "cn-bar-text" }, [h("strong", { text: "CBAM 대상 품목 조회" }), h("span", { text: "CN 코드나 품목명을 입력하면 대상 여부와 법령 근거를 확인할 수 있습니다." })]),
    h("form", { role: "search", onsubmit: (event) => { event.preventDefault(); location.hash = hrefFor(input.value); } }, [
      input, h("button", { class: "btn", type: "submit" }, [icon("search", 18), h("span", { text: "조회" })]),
    ]),
  ]);
}
