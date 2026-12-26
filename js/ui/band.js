// 화면 머리 띠(첫 화면이 아닌 화면). 화면 너비 끝까지 가는 띠에 제목과 한 줄 설명, 마지막 갱신 시각(app.js가 채운다)과 공유 단추를 둔다.
// 띠 전체에 메뉴마다 정해 둔 실제 사진을 깐다(photo/where.js). 사진이 없는 화면에는 점 지도를 옅게 깐다. 모두 꾸밈이라 읽어 주지 않는다.
import { h, moreHint, unsplit } from "./dom.js";
import { heroMap } from "./heromap.js";
import { photo, photoFor } from "./photo.js";
import { shareButton } from "./share.js";

const foot = (extra) => (extra ? h("div", { class: "band-tabs" }, moreHint(extra)) : null);   // 띠의 맨 아래 줄

// extra에는 띠의 맨 아래에 붙일 것(묶인 화면을 고르는 탭)을, picture에는 photo/where.js에 적은 이름을 넘긴다.
export function band(title, lead, extra, picture) {
  if (photoFor(picture)) return photoBand(title, lead, extra, picture);
  const map = heroMap();
  map.className = "band-map";
  map.setAttribute("aria-hidden", "true");
  return h("div", { class: "view-head bleed" }, [h("div", { class: "band-inner" }, [
    map,
    h("h1", {}, unsplit(title)),
    lead ? h("p", { class: "lead", text: lead }) : null,
    h("div", { class: "band-foot" }, [h("p", { class: "fresh", "data-fresh": "" }), shareButton()]),
  ]), foot(extra)]);
}

// 사진이 있는 화면: 점 지도 대신 띠 전체에 실제 사진을 깐다.
function photoBand(title, lead, extra, picture) {
  return h("div", { class: "view-head bleed", "data-photo": "" }, [
    photo(picture, "band", { eager: true, className: "band-photo" }),
    h("div", { class: "band-inner" }, [
      h("h1", {}, unsplit(title)),
      lead ? h("p", { class: "lead", text: lead }) : null,
      h("div", { class: "band-foot" }, [h("p", { class: "fresh", "data-fresh": "" }), shareButton()]),
    ]),
    foot(extra),
  ]);
}
