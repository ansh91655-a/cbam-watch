// 법령의 현행 여부(tools/laws/currency.py가 가린 것): 문서의 머리에는 한 줄로, 목록에는 짧은 표로 적는다.
// 통합본을 싣고 있는지, 반영되지 않은 정정이 있는지, 다른 법령을 고치는 규정인지, 개정이 없는지를 알린다.
import { h, pill } from "../../ui/dom.js";

const TONE = { consolidated: "ok", asis: "ok", behind: "warn" };

// 목록의 짧은 표
export function stateMark(state) {
  return state && state.key ? pill(state.short, TONE[state.key]) : null;
}

// 문서의 머리에 적는 한 줄. 함께 볼 법령이 이 사이트에 있으면 그 문서로 잇는다.
export function stateLine(state, acts) {
  if (!state || !state.key) return null;
  const links = (state.acts || []).map((id) => (acts || []).find((act) => act.id === id)).filter(Boolean);
  return h("p", { class: "law-state", "data-key": state.key }, [
    stateMark(state), h("span", { text: state.text }),
    ...links.map((act) => h("a", { href: `#law-${act.id}`, text: `${act.name} 보기` })),
  ]);
}

// 이 조각(부속서)을 고친 정정 규정: { by: 이름, href }. 없으면 null.
export function fixedBy(state, partId) {
  const by = state && state.parts && state.parts[partId];
  return by ? { by, href: state.acts && state.acts.length ? `#law-${state.acts[state.acts.length - 1]}.${partId}` : "#laws" } : null;
}
