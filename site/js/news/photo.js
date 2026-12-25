// 소식의 자료 사진 고르기. 원문 화면을 줄인 그림(item.thumb)이 없는 소식의 왼쪽에 놓는다.
// 제목과 낱말(topics)에 처음 걸리는 줄의 사진 가운데 하나를 소식의 번호로 고르므로 같은 소식에는 되도록 같은 사진이 놓인다.
// 한 목록 안에서 바로 앞의 몇 줄에 놓인 사진은 피한다. 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_news_photo.py).
const SUBJECTS = [
  [/알루미늄/, ["extrusion"]],
  [/하류|품목 ?확대|전구물질/, ["extrusion", "scrap", "yard"]],
  [/철강|열연|강관/, ["scrap", "ijmuiden", "dunes"]],
  [/시멘트/, ["cement"]],
  [/비료/, ["granules"]],
  [/전력|전기|배출권/, ["substation", "refinery", "dunes"]],
  [/영국/, ["westminster"]],
  [/의회|이사회|의장국|판결/, ["parliament", "chamber", "library"]],
  [/설명회|교육|행사|웨비나|세미나/, ["notes", "review"]],
  [/매뉴얼|해설서|가이드|초안|문서|서식|월간|특집/, ["files", "library", "calculator"]],
  [/가격|비용|인증서/, ["euro", "calculator"]],
  [/수출|무역|통상/, ["busan", "yard", "hamburg", "barcelona"]],
  [/간담회|논의|협의|인터뷰/, ["review", "notes"]],
  [/검증|인정|산정/, ["refinery", "cement", "files", "calculator"]],
  [/지원|컨설팅/, ["refinery", "ijmuiden", "review"]],
];
const REST = ["busan", "refinery", "files", "yard", "cement", "library", "hamburg", "dunes", "barcelona"];
const APART = 5;   // 같은 사진 사이에 둘 줄의 수

export const PHOTOS = [...new Set([...SUBJECTS.flatMap(([, ids]) => ids), ...REST])];

const seed = (text) => [...String(text)].reduce((sum, letter) => (sum * 31 + letter.codePointAt(0)) % 9973, 7);

function pick(item, recent) {
  const words = `${item.title || ""} ${(item.topics || []).join(" ")}`;
  for (const ids of [...SUBJECTS.filter(([word]) => word.test(words)).map(([, list]) => list), REST]) {
    const fresh = ids.filter((id) => !recent.includes(id));
    if (fresh.length) return fresh[seed(item.id) % fresh.length];
  }
  return REST[0];
}

// 목록의 소식마다 놓을 사진: Map(소식의 번호 → 사진의 이름). 그림이 있는 소식, 제목이 곧 내용인 한 줄 소식, 요약을 내린 소식은 뺀다.
export function photosFor(items) {
  const found = new Map();
  for (const item of items) {
    if (item.thumb || item.brief || item.withdrawn) continue;
    found.set(item.id, pick(item, [...found.values()].slice(-APART)));
  }
  return found;
}
