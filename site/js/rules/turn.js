// 날짜가 법령으로 정해진 시행: 그날이 되면 규제의 단계와 글을 바뀐 것으로 보여 준다. 바뀔 값은 사이트를 만들 때 함께 실어 둔다(tools/publish/rule_turn.py).
// 사이트를 그날 다시 만들지 않아도, 열어 둔 날짜에 맞는 단계가 보인다.
export function turned(rule, todayIso) {
  const { turn, ...rest } = rule;
  if (!turn || turn.date > todayIso) return rule;
  const after = { ...rest, ...turn.set };
  for (const key of Object.keys(turn.set)) if (turn.set[key] === null) delete after[key];
  return after;
}

export const bookOn = (body, todayIso) => ({ ...body, regulations: (body.regulations || []).map((rule) => turned(rule, todayIso)) });
