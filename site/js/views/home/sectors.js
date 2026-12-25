// 부문별 정보로 가는 칸. 부문마다의 사진을 화면 끝까지 이어 놓고, 가리킨 칸이 넓어진다.
// 누르면 그 부문의 대상 품목, 가이던스, 기본값, 소식을 모은 화면(#sector-<부문>)으로 간다. 가이던스의 원문과 국문은 그 화면에서 연다.
import { h } from "../../ui/dom.js";
import { tallPhoto } from "../../ui/photo.js";
import { section } from "./section.js";

// CBAM 대상 부문과 EU 집행위원회의 부문별 가이던스 번호
const SECTORS = [["steel", "철강", "5d"], ["aluminium", "알루미늄", "5e"], ["cement", "시멘트", "5a"], ["fertilisers", "비료", "5c"], ["hydrogen", "수소", "5b"], ["electricity", "전력", "5f"]];

const tile = ([key, name, no]) => h("a", { class: "sector", "data-sector": key, href: `#sector-${key}` }, [
  tallPhoto(`sector-${key}`),
  h("span", { class: "sector-text" }, [h("b", { text: name }), h("span", { text: `대상 품목, 가이던스 ${no}, 기본값, 소식` })]),
]);

export function sectors() {
  return section("sectors", { id: "h-sectors", title: "부문별 정보", href: "#sector", more: "부문별 정보 모두 보기", tone: "navy" }, [
    h("div", { class: "sectors" }, SECTORS.map(tile)),
  ]);
}
