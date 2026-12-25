// 규제마다 다른 세부 단계(입법 절차의 자료)를 다섯 시기로 묶어, 시기마다의 상태와 날짜를 셈한다. 규제끼리 한 표에서 견줄 수 있게 하려는 것이다.
// 화면 요소를 다루지 않으므로 node로 시험한다. 단계의 상태와 날짜는 규제 자료의 진행도(progress)와 연혁(timeline)에서 온다.
import { shortName, stepsOf } from "../procedure/model.js";

export const PHASES = [
  { key: "open", name: "제안·초안" },
  { key: "review", name: "심의·협상" },
  { key: "decide", name: "합의·채택" },
  { key: "publish", name: "관보 게재" },
  { key: "apply", name: "시행·적용" },
];

// 절차마다, 세부 단계가 어느 시기에 드는지. 적혀 있지 않은 시기는 그 절차가 따로 세지 않는 것이고(그런 일이 없었다는 뜻은 아니다. EEA 편입의 이사회 결정도 관보에 실린다), 분쟁과 소송은 법령이 만들어지는 길이 아니므로 싣지 않는다
const PLACE = {
  cod: { open: ["prepare", "proposal", "advisory"], review: ["ep-referral", "ep-committee", "ep-mandate", "council-position", "trilogue"], decide: ["provisional", "ep-endorse", "ep-adoption", "council-adoption", "signature"], publish: ["publication"], apply: ["entry", "application"] },
  delegated: { open: ["draft"], review: ["feedback"], decide: ["adoption", "scrutiny"], publish: ["publication"], apply: ["entry"] },
  implementing: { open: ["plan", "draft"], review: ["feedback", "committee"], decide: ["adoption"], publish: ["publication"], apply: ["entry"] },
  "own-resources": { open: ["proposal"], review: ["ep-referral", "ep-opinion"], decide: ["council-decision", "ratification"], apply: ["entry"] },
  agreement: { open: ["recommendation", "mandate"], review: ["negotiation"], decide: ["signature", "consent", "conclusion"], apply: ["entry"] },
  eea: { open: ["proposal"], review: ["position"], decide: ["joint", "constitutional"], apply: ["entry", "application"] },
  "uk-law": { review: ["consult"], decide: ["act", "made", "laid"], apply: ["force"], beside: { decide: "act" } },
};

// beside: 그 시기에 따로 적어야 하는 단계. 영국은 법률이 먼저 제정되고 하위 법령이 뒤따르므로, 하위 법령의 날짜만 적으면 법률이 그날 제정된 것으로 읽힌다.
// 그 절차의 단계를 시기로 나눈 것. 나누지 않는 절차면 null
export const placeOf = (key) => PLACE[key] || null;

const last = (rows) => rows[rows.length - 1] || null;

// 단계의 이름: 누가 하는 단계인지에 따라 뜻이 다른 것("의회: 협상 입장", "이사회: 협상 입장")은 기관을 남긴다
const stepName = (step) => (/^(의회|이사회): /.test(step.name) ? step.name.replace(": ", " ") : shortName(step));

// 한 시기의 상태: 진행 중인 단계가 있거나, 마친 단계와 남은 단계가 섞여 있으면 'now'
function stateOf(steps) {
  if (steps.some((step) => step.state === "now")) return "now";
  const passed = steps.filter((step) => step.state === "done" || step.state === "none").length;
  if (passed === steps.length) return "done";
  if (passed) return "now";
  return steps.some((step) => step.state === "next") ? "next" : "todo";
}

// 단계의 마지막 사건이 있은 날
const lastDay = (step) => { const event = step ? last([...step.events].sort((a, b) => a.date.localeCompare(b.date))) : null; return event ? event.date : ""; };

// [{ key, name, state, step, date, beside, ahead, aheadState, passed }]
//   step과 date는 그 시기에 마친 마지막 단계와 그 날(절차의 차례로 보며, 날짜가 기록된 단계를 앞세운다. 꼭 있지는 않은 단계는 그것뿐일 때만), beside는 따로 적는 단계({ step, date }, 없으면 null), ahead는 진행 중이거나 다음인 단계의 이름, aheadState는 그 상태("now", "next").
//   절차가 따로 세지 않는 시기는 state가 "skip"이고, 그 뒤의 시기까지 나아갔으면 passed가 참이다.
export function phasesOf(kind, rule) {
  const place = kind ? placeOf(kind.key) : null;
  if (!place) return null;
  const all = new Map(stepsOf(kind, rule).map((step) => [step.key, step]));
  const rows = PHASES.map((phase) => {
    const steps = (place[phase.key] || []).map((key) => all.get(key)).filter(Boolean);
    if (!steps.length) return { ...phase, state: "skip", step: "", date: "", beside: null, ahead: "", aheadState: "" };
    const finished = steps.filter((step) => step.state === "done" || step.state === "none");
    const must = finished.filter((step) => !step.optional);
    const done = last(must.filter((step) => step.events.length)) || last(must) || last(finished);
    const other = finished.find((step) => step.key === (place.beside || {})[phase.key] && step !== done && lastDay(step));
    const ahead = steps.find((step) => step.state === "now") || steps.find((step) => step.state === "next");
    return { ...phase, state: stateOf(steps), step: done ? stepName(done) : "", date: lastDay(done), beside: other ? { step: stepName(other), date: lastDay(other) } : null, ahead: ahead ? stepName(ahead) : "", aheadState: ahead ? ahead.state : "" };
  });
  return rows.map((row, index) => ({ ...row, passed: rows.slice(index + 1).some((later) => ["done", "now"].includes(later.state)) }));
}
