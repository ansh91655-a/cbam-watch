// 규제를 현재 단계로 나누는 기준. 화면 요소를 다루지 않는다(규제 화면의 구성도와 표, 목록이 쓴다: views/rules/의 map, phases, dates, group).
// 자료의 tone(단계의 갈래)을 따르되, 채택은 되었고 시행 전인 것은 '채택 전'이 아니라 '채택, 시행 대기'에 넣는다.
import { adopted } from "../cn/stage.js";

// 채택 전, 채택되어 시행 대기, 시행 중, 분쟁이나 통상 협의, 종료
export const STAGES = ["progress", "adopted", "live", "dispute", "ended"];

export function stageOf(rule) {
  const tone = rule.tone || "progress";
  if (tone === "progress" && adopted(rule)) return "adopted";
  return STAGES.includes(tone) ? tone : "progress";
}

// 단계의 색을 정하는 이름(data-tone). 한 규제의 진행선과 단계 표시가 같은 색이 되게 모두 이것을 쓴다.
export const toneOf = (rule) => (stageOf(rule) === "adopted" ? "adopted" : rule.tone || "progress");
