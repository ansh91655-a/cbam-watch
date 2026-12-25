// 화면마다 적는 '출처 확인'과 '내용 변경'의 글. 출처를 확인한 시각과 내용이 바뀐 날은 뜻이 다르므로 나누어 적는다.
// 화면 요소를 다루지 않으므로 브라우저 없이도 볼 수 있다.
import { daysSince, minute } from "./format.js";

export const STALE_DAYS = 5; // 출처를 이보다 오래 확인하지 못했으면 알린다.

// site: 게시 자료의 site.json(lastCollected: 출처를 마지막으로 확인한 시각, changedOn: 내용이 바뀐 날). { text, state }
export function freshness(site) {
  const checked = site.lastCollected || site.builtAt;
  if (!checked) return { state: "bad", text: "게시 데이터를 불러오지 못했습니다." };
  const text = [`출처 확인 ${minute(checked)}`, site.changedOn ? `내용 변경 ${site.changedOn}` : ""].filter(Boolean).join(" · ");
  const age = daysSince(checked);
  if (age === null || age <= STALE_DAYS) return { state: "ok", text };
  return { state: "stale", text: `${text}. ${age}일 동안 출처를 확인하지 못했습니다. 최신 내용은 원문에서 확인해 주세요.` };
}
