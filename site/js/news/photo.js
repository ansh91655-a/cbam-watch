// 소식의 자료 사진 고르기. 원문 화면을 줄인 그림(item.thumb)이 없는 소식의 왼쪽에 놓는다.
// 내용과 맞는 사진이 있을 때만 놓는다(2026-12-25 결정): 아래 표의 낱말이 제목이나 다룬 내용(topics)에 있으면 그 줄의 사진만 쓰고,
// 어느 줄에도 걸리지 않으면 사진 없이 둔다(국내 동향의 소식에는 '국내'를 덧붙여 본다). 줄은 위에서부터 보므로 뜻이 좁은 것을 위에 적는다. 새 줄을 더할 때는 낱말이 가리키는 것이 사진에 보이는지 확인한다.
// 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_news_photo.py).
import { isAside } from "../toolkit/shelf.js";

const SUBJECTS = [
  [/설명회|교육|세미나|웨비나/, ["lecture", "auditorium", "notes"]],
  [/영국/, ["westminster"]],
  [/간담회/, ["boardroom"]],
  [/컨설팅/, ["consult"]],
  [/해설서|핸드북|매뉴얼|가이드북|사례집/, ["handbooks"]],
  [/알루미늄/, ["extrusion"]],
  [/철강|열연|강관|강판/, ["molten", "pipes", "scrap", "ijmuiden"]],
  [/시멘트/, ["cement"]],
  [/비료/, ["granules"]],
  [/유럽의회/, ["parliament", "chamber"]],
  [/인증서|환율|유로/, ["euro", "eurocoin"]],
  [/재판소|법원|판결|이행규정|위임규정/, ["library"]],
  [/전력/, ["substation"]],
  [/인프라|계측/, ["meters"]],
  [/배출량|MRV|배출권거래제|온실가스/, ["chimneys", "refinery"]],
  [/수출.*국내/, ["busan"]],
  [/수출|무역/, ["yard"]],
];
export const APART = 5;   // 같은 그림 사이에 둘 줄의 수

export const PHOTOS = [...new Set(SUBJECTS.flatMap(([, ids]) => ids))];

const seed = (text) => [...String(text)].reduce((sum, letter) => (sum * 31 + letter.codePointAt(0)) % 9973, 7);

// 맞는 줄의 사진 가운데 바로 앞의 몇 줄에 놓이지 않은 것을 소식의 번호로 고른다. 모두 놓였으면 되풀이하지 않고 비워 둔다.
function pick(item, recent) {
  const words = `${item.title || ""} ${(item.topics || []).join(" ")}${item.topic === "korea" ? " 국내" : ""}`;
  const [, ids] = SUBJECTS.find(([word]) => word.test(words)) || [null, []];
  const fresh = ids.filter((id) => !recent.includes(id));
  return fresh.length ? fresh[seed(item.id) % fresh.length] : "";
}

// 소식마다 놓을 사진: Map(소식의 번호 → 사진의 이름). items는 게시한 소식 전체이고 새것부터 놓여 있어야 한다.
// 어느 화면에서나, 검색 조건을 걸어도 같은 소식에는 같은 사진이 놓이도록 화면의 목록이 아니라 주제마다의 전체 차례로 고른다.
// 그림이 있는 소식, 제목이 곧 내용인 한 줄 소식은 비워 두고, 요약을 내린 소식은 세지 않는다.
export function photosFor(items) {
  const found = new Map();
  const rows = new Map();   // 주제(목록에 싣지 않는 자료는 따로) → 지난 줄에 놓은 사진의 이름. 놓지 않은 줄은 빈 글
  for (const item of items) {
    if (item.withdrawn) continue;
    const key = `${item.topic || ""}${isAside(item) ? "+" : ""}`;
    const past = rows.get(key) || [];
    const photo = item.thumb || item.brief ? "" : pick(item, past.slice(-APART));
    rows.set(key, [...past, photo]);
    if (photo) found.set(item.id, photo);
  }
  return found;
}
