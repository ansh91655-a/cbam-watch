// 첫 화면의 큰 머리: 제목과 단추(새 소식, 지금 인증서 가격), 한국에서 EU의 항구로 가는 길을 그린 점 지도, 새 소식 한 줄, 앞으로 12개월 일정.
import { h } from "../../ui/dom.js";
import { heroMap } from "../../ui/heromap.js";
import { photo, photoLine } from "../../ui/photo.js";
import { ticker } from "../../ui/ticker.js";
import { ahead } from "./ahead.js";
import { priceChip } from "./pricechip.js";

// dated는 날짜가 있는 소식(날짜 차례), ordered는 그것을 첫 화면에 먼저 보일 차례로 놓은 것(news/lead.js)
export function hero(book, events, items, dated, ordered = dated) {
  const pictured = new URLSearchParams(location.search).get("hero") !== "map";  // 시안: ?hero=map이면 지금의 점 지도
  return h("section", { class: "hero bleed", "data-photo": pictured ? "" : null, "aria-label": "소개와 주요 현황" }, [pictured ? photo("home", "hero", { eager: true, phone: "tall", className: "hero-photo" }) : null, h("div", { class: "hero-inner" }, [
    pictured ? photoLine("home") : heroMap(),
    h("div", { class: "hero-copy" }, [
      h("p", { class: "hero-fresh", "data-fresh": "" }),
      h("h1", {}, ["EU 탄소국경조정제도", h("br"), "CBAM ", h("span", { class: "hl", text: "규제 동향" })]),
      h("div", { class: "hero-actions" }, [
        h("a", { class: "btn btn-main", href: "#news", text: "새 소식 보기" }),
        priceChip(book),
      ]),
    ]),
    // 최근 소식의 제목이 한 줄씩 돌아간다(중요도가 보통 이상인 것부터). 지도에는 이름이나 설명글을 붙이지 않는다(그림의 설명은 화면 낭독기용 글에만 있다).
    h("div", { class: "hero-strip" }, ticker(ordered)),
    ahead(events),
  ])]);
}
