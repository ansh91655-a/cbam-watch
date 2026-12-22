// 상담 창구: 정부 합동 헬프데스크의 전화, 자료실, 지원사업 신청, 국내 검증기관. 기업 활용 자료의 맨 위에 놓는다.
import { h, safeLink } from "../ui/dom.js";
import { icon } from "../ui/icons.js";

export function phoneLink(phone, attrs = {}) {
  return h("a", { href: `tel:${phone.replace(/\D/g, "")}`, ...attrs }, [icon("phone", 16), h("span", { text: phone })]);
}

export function contactList(contacts) {
  if (!contacts.length) return null;
  return h("section", { class: "contacts", "aria-label": "상담과 신청 창구" }, contacts.map((row) => {
    const link = safeLink(row.link, row.linkName || "바로가기", { class: "contact-link" });
    if (link) link.append(icon("out", 14));
    return h("div", { class: "contact" }, [
      h("p", { class: "contact-org", text: row.org }),
      h("h2", { text: row.name }),
      h("p", { class: "contact-about", text: row.about }),
      h("p", { class: "contact-ways" }, [row.phone ? phoneLink(row.phone, { class: "contact-phone" }) : null, link]),
    ]);
  }));
}
