// 규제를 현재 단계로 나누는 기준. 화면 요소를 다루지 않는다(규제 화면의 '단계별 현황'이 쓴다: views/rules/stageboard.js).
// 자료의 tone(단계의 갈래)을 따르되, 채택은 되었고 시행 전인 것은 '채택 전'이 아니라 '채택, 시행 대기'에 넣는다.
import { adopted } from "../cn/stage.js";

export const STAGES = [
  { key: "progress", name: "채택 전", about: "제안, 심의, 협상이 진행 중인 규제입니다.", art: "spot-parliament" },
  { key: "adopted", name: "채택, 시행 대기", about: "채택되었으나 아직 시행되지 않은 규제입니다.", art: "spot-schedule" },
  { key: "live", name: "시행 중", about: "현재 적용되는 규제입니다.", art: "spot-law" },
  { key: "dispute", name: "분쟁·통상 협의", about: "분쟁 절차나 통상 협의가 진행 중인 사안입니다.", art: "spot-court" },
  { key: "ended", name: "종료", about: "적용 기간이나 절차가 끝난 건입니다.", art: "spot-archive" },
];
const KEYS = new Set(STAGES.map((stage) => stage.key));

export function stageOf(rule) {
  const tone = rule.tone || "progress";
  if (tone === "progress" && adopted(rule)) return "adopted";
  return KEYS.has(tone) ? tone : "progress";
}

// 단계마다 그 단계의 규제: [{ ...단계, rules }]. 규제가 없는 단계는 싣지 않는다.
export function byStage(rules) {
  return STAGES.map((stage) => ({ ...stage, rules: (rules || []).filter((rule) => stageOf(rule) === stage.key) })).filter((stage) => stage.rules.length);
}

// 규제 이름 아래의 한 줄. 시행 중인 것은 모두 같은 단계라 법령의 종류와 번호를, 나머지는 지금 단계를 적는다.
export function underName(rule) {
  if (stageOf(rule) !== "live") return rule.stage;
  const numbers = String(rule.official || "").match(/\(EU\) \d{4}\/\d+/g) || [];
  return [rule.kind, numbers.join(", ")].filter(Boolean).join(" ");
}
