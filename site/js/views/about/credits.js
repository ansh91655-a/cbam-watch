// 이용 안내의 '사진 출처': 화면에 쓴 사진마다 무엇을 어디에서 찍은 것인지, 찍은 사람과 게시 페이지를 적는다. 목록은 sources/photos.json에서 온다.
import { PHOTOS } from "../../photo/book.js";
import { h, safeLink } from "../../ui/dom.js";
import { icon } from "../../ui/icons.js";

const LICENCE = "https://unsplash.com/license";

const row = (one) => h("li", {}, [
  h("span", { text: one.place ? `${one.shows}, ${one.place}` : one.shows }),
  safeLink(one.page, one.by),
]);

export function credits() {
  return h("section", { class: "panel about-card", "aria-labelledby": "h-credits" }, [
    h("h2", { id: "h-credits" }, [h("span", { class: "chipicon" }, icon("photo", 20)), h("span", { text: "사진 출처" })]),
    h("p", {}, ["화면의 사진은 사진 공유 사이트 Unsplash에 게시된 실제 사진이며, ", safeLink(LICENCE, "Unsplash 라이선스"), "에 따라 사용합니다. 사진 속 장소, 시설, 인물은 이 사이트와 관계가 없습니다."]),
    h("ul", { class: "credits" }, Object.values(PHOTOS).map(row)),
  ]);
}
