// '계산 근거와 가정'의 갈래: 글의 열쇠(data/calc.json, ukcalc.json, countries.json의 notes[].key)마다 어느 갈래에 드는지.
// 같은 갈래의 글은 한데 모이고, 갈래는 처음 나온 글의 차례를 따른다. 화면 요소를 다루지 않는다(tests/test_calc_notes.py가 열쇠가 빠지지 않았는지 본다).
const TOPICS = {
  "인증서 수": ["certificate"],
  "기본값": ["defaults", "origin", "other", "revised", "review"],
  "마크업": ["markup"],
  "CBAM 벤치마크": ["benchmark", "update", "route"],
  "CBAM 계수": ["factor", "cscf"],
  "실제배출량": ["actual", "indirect"],
  "전구물질": ["precursors", "precursor"],
  "탄소가격 차감": ["carbon-price", "carbon-built", "default-carbon", "reference"],
  "인증서 가격": ["price", "fee"],
  "신고인과 면제": ["who"],
  "납세의무자": ["payer"],
  "요율": ["rates"],
  "적용한 고시": ["draft"],
  "신고 방법": ["choice", "intensity"],
  "탄소가격 경감": ["relief", "conversion"],
  "수치의 반올림": ["rounding"],
  "신고와 납부": ["payment"],
  "영국 CBAM": ["uk"],
};
const OTHER = "기타";
const topicOf = new Map(Object.entries(TOPICS).flatMap(([name, keys]) => keys.map((key) => [key, name])));

// [{ name, items }]
export function byTopic(items) {
  const groups = new Map();
  for (const item of items) {
    const name = topicOf.get(item.key) || OTHER;
    groups.set(name, [...(groups.get(name) || []), item]);
  }
  return [...groups].map(([name, mine]) => ({ name, items: mine }));
}
