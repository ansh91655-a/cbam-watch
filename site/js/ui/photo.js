// 실제 사진(assets/photos/<id>-<쓰임새>.webp). 파일은 tools/photos가 만들고, 어디에 놓을지는 photo/where.js가 정한다.
// 사진은 꾸밈이므로 화면 낭독기에는 읽히지 않는다(alt=""). 화면에는 사진의 장소나 작가를 적지 않는다. 출처는 sources/photos.json에 있다.
import { SIZE } from "../photo/size.js";
import { WHERE } from "../photo/where.js";
import { h } from "./dom.js";

export const photoFor = (name) => (Object.hasOwn(WHERE, name) ? WHERE[name] : null);

function image(id, shape, eager) {
  const [width, height] = SIZE[shape];
  // src는 맨 뒤에: 먼저 적으면 '화면에 가까워지면 받기'(lazy)가 정해지기 전에 받기 시작하는 브라우저가 있다. 받지 못하면 깨진 그림 표시 대신 바탕만 남긴다
  return h("img", { alt: "", width, height, decoding: "async", loading: eager ? null : "lazy", fetchpriority: eager ? "high" : null, onerror: (event) => event.target.remove(), src: `assets/photos/${id}-${shape}.webp` });
}

// 화면 너비를 다 채우는 두 꼴은 휴대폰에 작게 자른 것을 준다. 먼저 받아 두는 쪽(js/early.js)도 같은 너비에서 나눈다
const PHONE = "(max-width: 700px)";
const ON_PHONE = { hero: "tall", band: "narrow" };
const sized = (id, shape, eager) => (ON_PHONE[shape] ? h("picture", {}, [h("source", { media: PHONE, srcset: `assets/photos/${id}-${ON_PHONE[shape]}.webp` }), image(id, shape, eager)]) : image(id, shape, eager));

const frame = (body, className = "") => h("span", { class: `photo ${className}`.trim(), "aria-hidden": "true" }, body);

// name: 그림의 이름, shape: 쓰임새(band, card)
export function photo(name, shape, { eager = false, className = "" } = {}) {
  const id = photoFor(name);
  return id ? frame(sized(id, shape, eager), className) : null;
}

// 화면을 가득 채우는 사진(첫 화면의 장면). id를 바로 받는다
export const widePhoto = (id, eager = false) => frame(sized(id, "hero", eager));

// 세로로 자른 사진(첫 화면의 바로가기와 부문별 정보처럼 세로로 긴 칸)
export const tallPhoto = (name) => { const id = photoFor(name); return id ? frame(image(id, "tall", false)) : null; };

// 사진의 id를 바로 적는 자리(기업 활용 자료의 묶음과 업무 순서)의 카드 사진
export const cardPhoto = (id, className = "") => (id ? frame(image(id, "card", false), className) : null);
