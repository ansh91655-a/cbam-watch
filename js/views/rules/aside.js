// 규제 화면의 오른쪽 칸: 원문과 국문 번역, 해설서, 규정에서 찾기.
import { h } from "../../ui/dom.js";
import { icon } from "../../ui/icons.js";
import { findPanel } from "../../ui/lawfind.js";

// 오른쪽 칸: 이 규제의 원문과 국문 번역으로 가는 길, 그리고 규정에서 찾기(질문을 적으면 관련 조문의 위치를 알려 준다).
// read: 이 규제를 관련 화면으로 가리킨 해설서의 절들(laws/refs.js의 readRule)
export function aside(rule, acts, read) {
  const own = acts.filter((act) => act.rule === rule.id);
  return h("aside", { class: "rule-aside", "aria-label": "규정 원문과 해설서" }, [
    own.length ? h("div", { class: "law-open" }, [
      h("strong", { text: "원문과 국문 번역" }),
      h("p", { text: "조문별로 원문과 번역을 나란히 볼 수 있습니다." }),
      ...own.map((act) => h("a", { href: `#law-${act.id}` }, [h("span", { text: act.name }), icon("next", 15)])),
    ]) : null,
    read.length ? h("div", { class: "law-open" }, [
      h("strong", { text: "해설서에서 보기" }),
      h("p", { text: "이 규제의 내용을 설명한 해설서 항목입니다." }),
      ...read.map((one) => h("a", { href: one.href }, [h("span", { text: one.title }), icon("next", 15)])),
    ]) : null,
    rule.group === "uk" ? null : findPanel({ examples: ["인증서 제출 기한", "내재배출량 검증", "기본값"] }),   // 찾는 글이 EU의 법령뿐이라 영국 규제에는 놓지 않는다
  ]);
}
