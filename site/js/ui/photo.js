// 실제 사진(assets/photos/<id>-<쓰임새>.webp). 파일은 tools/photos가 만들고, 어디에 놓을지는 photo/where.js가 정한다.
// 사진은 꾸밈이므로 화면 낭독기에는 읽히지 않는다(alt=""). 큰 사진에는 장소와 찍은 사람을 작게 적는다.
import { PHOTOS } from "../photo/book.js";
import { WHERE } from "../photo/where.js";
import { h } from "./dom.js";

const SIZE = { hero: [2000, 840], tall: [900, 760], band: [1500, 480], card: [720, 450] };

export const photoFor = (name) => (Object.hasOwn(WHERE, name) ? WHERE[name] : null);

function image(id, shape, eager) {
  const [width, height] = SIZE[shape];
  return h("img", { src: `assets/photos/${id}-${shape}.webp`, alt: "", width, height, decoding: "async", loading: eager ? null : "lazy", fetchpriority: eager ? "high" : null });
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

// 사진 아래의 한 줄: 무엇을 어디에서 찍은 것인지와 찍은 사람
export function photoLine(name, className = "") {
  const one = PHOTOS[photoFor(name)];
  if (!one) return null;
  return h("p", { class: `photo-line ${className}`.trim() }, [
    h("span", { text: one.place ? `${one.shows}, ${one.place}` : one.shows }),
    one.by ? h("span", { text: `사진 ${one.by}` }) : null,
  ]);
}
