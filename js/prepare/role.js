// 준비 목록과 첫 신고 일정에서 보던 역할을 기억해(ui/keep.js), 두 화면을 오가거나 다시 열어도 그 역할로 이어지게 한다.
// 처음 온 사람에게는 제3국 사업자(한국 생산기업)를 먼저 보여 준다: 국내 방문자의 대부분이 생산기업이다.
import { recall, remember } from "../ui/keep.js";

const KEY = "cbam.role";
const FIRST = "operator";

// 고르는 줄에 놓는 차례: 처음에 보여 주는 역할이 맨 앞이다
export const inOrder = (roles) => [...(roles || [])].sort((a, b) => Number(b.key === FIRST) - Number(a.key === FIRST));

// 주소에 역할이 없을 때 열 역할: 앞에 보던 역할, 없으면 맨 앞의 역할
export function startRole(roles, storage) {
  const last = recall(KEY, storage);
  const found = (roles || []).find((one) => one.key === last) || inOrder(roles)[0];
  return found ? found.key : "";
}

export const keepRole = (key, storage) => remember(KEY, key, storage);
