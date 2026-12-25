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

// name: 그림의 이름, shape: 쓰임새(hero, band, card). phone: 휴대폰에서 바꿔 쓸 쓰임새
export function photo(name, shape, { eager = false, phone = "", className = "" } = {}) {
  const id = photoFor(name);
  if (!id) return null;
  const picture = phone
    ? h("picture", {}, [h("source", { media: "(max-width: 700px)", srcset: `assets/photos/${id}-${phone}.webp` }), image(id, shape, eager)])
    : image(id, shape, eager);
  return h("span", { class: `photo ${className}`.trim(), "aria-hidden": "true" }, picture);
}

// 사진의 id를 바로 적는 자리(기업 활용 자료의 묶음과 업무 순서)의 카드 사진
export const cardPhoto = (id, className = "") => (id ? h("span", { class: `photo ${className}`.trim(), "aria-hidden": "true" }, image(id, "card", false)) : null);
