// 상담 창구. 정부 합동 헬프데스크의 전화를 사진과 함께 크게 놓고, 자료실, 지원사업 신청, 국내 검증기관을 그 옆에 둔다. 기업 활용 자료의 맨 위에 놓는다.
import { h, safeLink } from "../ui/dom.js";
import { icon } from "../ui/icons.js";
import { cardPhoto } from "../ui/photo.js";

export function phoneLink(phone, attrs = {}) {
  return h("a", { href: `tel:${phone.replace(/\D/g, "")}`, ...attrs }, [icon("phone", 16), h("span", { text: phone })]);
}

function ways(row) {
  const link = safeLink(row.link, row.linkName || "바로가기", { class: "contact-link" });
  if (link) link.append(icon("out", 14));
  return h("p", { class: "contact-ways" }, [row.phone ? phoneLink(row.phone, { class: "contact-phone" }) : null, link]);
}

const contact = (row, main) => h("div", { class: main ? "contact contact-main" : "contact" }, [
  h("div", { class: "contact-text" }, [h("p", { class: "contact-org", text: row.org }), h("h2", { text: row.name }), h("p", { class: "contact-about", text: row.about })]),
  ways(row),
  main ? cardPhoto("deskphone", "contact-photo") : null,
]);

// 전화가 있는 첫 창구를 크게 놓는다
export function contactDesk(contacts) {
  if (!contacts.length) return null;
  const main = contacts.find((row) => row.phone) || contacts[0];
  return h("section", { class: "contacts", "aria-label": "상담과 신청 창구" }, [contact(main, true), h("div", { class: "contact-rest" }, contacts.filter((row) => row !== main).map((row) => contact(row, false)))]);
}
