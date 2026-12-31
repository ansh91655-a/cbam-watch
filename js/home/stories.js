// 첫 화면의 '주요 소식'에 놓을 소식을 고른다. 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_stories.py).
import { photosFor } from "../news/photo.js";

const FRONT = 4;   // 큰 자리에 놓을 소식을 찾아볼 범위

// 소식마다의 자료 사진. 첫 화면에는 원문 화면을 줄인 그림(글자가 읽히지 않는다)을 쓰지 않으므로, 그 소식에도 내용에 맞는 사진이 있으면 그것을 쓴다.
export function pictures(items) {
  const usual = photosFor(items);
  const without = photosFor(items.map((item) => ({ ...item, thumb: null })));
  return new Map(items.map((item) => [item.id, usual.get(item.id) || (item.thumb && without.get(item.id)) || ""]));
}

// rows: 먼저 놓을 차례의 소식. 앞의 몇 건 가운데 사진이 있는 첫 소식을 큰 자리에 놓고 나머지를 옆의 줄에 차례대로 놓는다. 사진이 없으면 맨 앞의 소식이 큰 자리에 간다.
// 옆의 줄에는 이 자리에 이미 놓인 사진을 되풀이하지 않는다(shown: 소식의 번호 → 놓을 사진).
export function arrange(rows, photos, count) {
  const main = rows.slice(0, FRONT).find((item) => photos.get(item.id)) || rows[0] || null;
  const others = rows.filter((item) => item !== main).slice(0, count);
  const shown = new Map();
  for (const item of [main, ...others]) {
    const photo = item && photos.get(item.id);
    if (photo && ![...shown.values()].includes(photo)) shown.set(item.id, photo);
  }
  return { main, others, shown };
}
