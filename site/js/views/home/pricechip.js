// 큰 머리의 단추 줄에 두는 지금 인증서 가격. 누르면 인증서 가격 화면(#price)으로 간다.
// 가격이 아직 없으면 예전처럼 '인증서 가격 보기' 단추를 둔다.
import { h } from "../../ui/dom.js";
import { price, signed } from "../../ui/format.js";

export function priceChip(book) {
  const rows = (book && book.prices) || [];
  if (!rows.length) return h("a", { class: "btn btn-ghost", href: "#price", text: "인증서 가격 보기" });
  const latest = rows[rows.length - 1];
  const before = rows[rows.length - 2];
  const change = before ? latest.value - before.value : null;
  const unit = book.unit || "유로";
  return h("a", { class: "price-chip", href: "#price", "aria-label": `CBAM 인증서 가격 ${price(latest.value)} ${unit}, ${latest.label}. 가격 자세히 보기` }, [
    h("span", { class: "pc-label", text: "CBAM 인증서 가격" }),
    h("span", { class: "pc-value" }, [h("b", { text: price(latest.value) }), h("small", { text: unit })]),
    h("span", { class: "pc-note" }, [
      h("span", { text: latest.label }),
      change !== null ? h("span", { class: "pc-change", "data-dir": change > 0 ? "up" : change < 0 ? "down" : null, text: `직전 대비 ${signed(change)}` }) : null,
    ]),
  ]);
}
