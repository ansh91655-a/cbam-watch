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

// 이 조각(부속서)을 고친 규정들: [{ by: 이름, verb: 개정이나 정정, from: 뒤늦게 적용될 때의 시작일(없을 수 있다), href }].
// 부속서를 통째로 바꿔 넣는 법령에서는 새 부속서의 조각이 annex-i-2처럼 이어 매겨지므로, 뒤의 번호를 떼고도 찾는다.
export function fixedBy(state, partId) {
  const parts = (state && state.parts) || {};
  const name = partId.replace(/^(annex-[ivxlc]+)-\d+$/, "$1");
  return (parts[partId] || parts[name] || []).map((change) => ({ ...change, href: change.celex ? `#law-${change.celex}.${name}` : "#laws" }));
}
