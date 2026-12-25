// 규정 원문 화면에 쓰는 말: 문서의 갈래마다 다른 이름과 안내. 화면의 다른 모듈이 함께 쓴다.
import { dated } from "../../docs/dated.js";
import { count } from "../../ui/format.js";

export const FOLDED = { front: "제목과 근거", recitals: "전문", closing: "맺음말", notes: "각주", cover: "표지와 일러두기" };  // 접어 두는 조각
// 갈래마다 다른 말: 법령과, EU 집행위원회가 낸 문서(가이던스와 질의응답, 등록부 이용 안내서, 보고서와 안내 자료)
const WORDS = {
  act: { piece: "조문", toc: "이 법령의 목차", source: "EUR-Lex에서 원문 보기",
    credit: "원문: © European Union, EUR-Lex. 출처를 밝히고 재이용합니다. 번역: 이 사이트(용어집의 표기를 따릅니다)." },
  doc: { piece: "부분", toc: "이 문서의 목차", source: "원문 PDF 보기",
    credit: "원문: © European Union, EU 집행위원회 조세·관세동맹 총국. 출처를 밝히고 재이용합니다. 번역: 이 사이트(용어집의 표기를 따릅니다)." },
};
// 문서의 성격을 알리는 말(갈래마다)
const NATURE = {
  guide: "EU 집행위원회가 발간한 설명 자료로 법적 구속력은 없습니다. PDF의 본문과 표를 수록했으며, 수식과 그림은 원문 PDF에서 확인해 주세요.",
  manual: "EU 집행위원회가 발간한 등록부 이용 안내서입니다. PDF의 본문과 표를 수록했으며, 화면 예시는 원문 PDF에서 확인해 주세요.",
  paper: "EU 집행위원회가 발간한 자료로 법적 구속력은 없습니다. PDF의 본문과 표를 수록했으며, 그림은 원문 PDF에서 확인해 주세요.",
};
// 번역이 준비된 정도에 따라 머리의 안내가 달라진다(퍼센트는 적지 않는다)
const LEADS = {
  ready: "국문은 이 사이트의 비공식 번역입니다.",
  partial: "국문은 이 사이트의 비공식 번역입니다. 검수를 마친 번역만 제공하며, 나머지 문단은 ‘번역 준비 중’으로 표시합니다.",
  none: "이 문서의 국문 번역은 준비 중이며, 현재 원문만 제공합니다.",
};

export const isAct = (act) => (act.group || "act") === "act";
export const wordsOf = (act) => (isAct(act) ? WORDS.act : WORDS.doc);

export function note(act, state) {
  const lead = LEADS[state];
  if (!isAct(act)) return `${lead} ${NATURE[act.group] || NATURE.guide}`;
  return `${lead} 법적 효력은 유럽연합 관보에 게재된 원문에 있습니다.${act.consolidated ? " 통합본은 개정 내용을 하나로 정리한 참고용 문서입니다." : ""}`;
}

export function about(act) {
  if (!isAct(act)) return [act.official, act.pages ? `${count(act.pages)}쪽` : "", dated(act)].filter(Boolean).join(", ");
  return `${act.official}${act.consolidated ? `, ${act.consolidated} 통합본` : ""}`;
}
