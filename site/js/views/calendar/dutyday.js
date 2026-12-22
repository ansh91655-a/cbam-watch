// 의무 일정의 한 날: 왼쪽에 날짜 칸, 오른쪽에 그날의 의무를 차례로 놓는다. 같은 날의 의무를 한 칸에 모아 날짜를 되풀이해 적지 않는다.
import { repeatName } from "../../calendar/repeat.js";
import { h, safeLink } from "../../ui/dom.js";
import { countdown, koreanDate } from "../../ui/format.js";
import { outMark } from "../../ui/outmark.js";
import { lawRefs } from "../../ui/lawrefs.js";

function dateBox(iso) {
  return h("span", { class: "date-box", "aria-hidden": "true" }, [
    h("span", { text: `${iso.slice(0, 4)}.${Number(iso.slice(5, 7))}` }),
    h("b", { text: Number(iso.slice(8, 10)) }),
  ]);
}

const aside = (name, text) => (text ? h("p", { class: "duty-supplier" }, [h("b", { text: name }), h("span", { text })]) : null);

function duty(one, refs) {
  const link = safeLink(one.link, one.basis);
  if (link) link.append(outMark());
  return h("article", { class: "duty", id: `duty-${one.id}`, tabindex: "-1" }, [
    h("h4", { class: "duty-head" }, [
      h("strong", { text: one.title }),
      h("span", { class: "duty-tags" }, [
        h("span", { class: "pill", "data-scheme": one.scheme, text: one.schemeName }),
        h("span", { class: "pill", "data-tone": one.kind === "기한" ? "due" : null, text: one.kind }),
        one.repeat ? h("span", { class: "pill", text: repeatName(one) }) : null,
      ]),
    ]),
    h("p", { class: "duty-who" }, [h("span", { text: "대상" }), h("span", { text: one.who })]),
    h("p", { class: "duty-text", text: one.text }),
    aside("생산자 준비 사항", one.supplier),
    aside("검증기관 참고 사항", one.verifier),
    h("p", { class: "duty-basis" }, [h("span", { text: "근거" }), link || h("span", { text: one.basis })]),
    lawRefs(refs, "국문 번역"),
  ]);
}

// date: 날짜, duties: 그날의 의무, refs: { 의무 id: 근거 조문 }. 앞으로 올 날에는 남은 날 수를 함께 적는다.
export function dutyDay(date, duties, todayIso, refs) {
  const past = date < todayIso;
  return h("li", { class: "duty-day", "data-past": past ? "true" : null, "data-kind": duties.some((one) => one.kind === "기한") ? "기한" : null }, [
    dateBox(date),
    h("div", { class: "duty-stack" }, [
      h("p", { class: "duty-when" }, [h("time", { datetime: date, text: koreanDate(date) }), past ? null : h("span", { text: countdown(date) })]),
      ...duties.map((one) => duty(one, refs[one.id])),
    ]),
  ]);
}
