// 규제에 이어 주는 도구. 규제 자료의 tool에 이름이 적힌 규제만 보여 준다(이름은 tools/publish/regulations.py의 TOOLS와 같다).
import { h } from "../../ui/dom.js";
import { icon } from "../../ui/icons.js";

const TOOLS = {
  calc: { href: "#calc", icon: "emissions", name: "인증서 비용 추정", text: "이 규정의 값과 계산식으로 품목별 인증서 수와 비용을 추정할 수 있습니다." },
  countries: { href: "#countries", icon: "countries", name: "국가별 기본값 비교", text: "이 규정의 표에 적힌 국가별 기본값을 품목별로 비교할 수 있습니다." },
  ukcalc: { href: "#ukcalc", icon: "pound", name: "영국 CBAM 비용 추정", text: "영국 정부가 공표한 기본값과 분기별 요율로 품목별 세액을 추정할 수 있습니다." },
};

export function tool(rule) {
  const one = TOOLS[rule.tool];
  if (!one) return null;
  return h("a", { class: "rule-tool", href: one.href }, [
    h("span", { class: "chipicon" }, icon(one.icon, 20)),
    h("span", { class: "rule-tool-body" }, [h("strong", { text: one.name }), h("span", { text: one.text })]),
    icon("next", 18),
  ]);
}
