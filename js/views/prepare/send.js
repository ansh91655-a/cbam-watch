// 준비 목록 맨 위의 '보낼 자료': 무엇을, 누구에게, 언제까지, 어떤 양식으로 보내는지를 네 줄로 적는다(지금은 제3국 사업자에게만 있다. data/prepare.json의 send).
// 신고 기한의 날짜는 의무 일정에서 다가오는 것을 읽는다. 양식은 사이트에 보관한 사본이 있으면 바로 내려받고, 없으면 작성 안내로만 간다.
import { occurrence } from "../../prepare/plan.js";
import { h, safeLink } from "../../ui/dom.js";
import { bytes, countdown, koreanDate } from "../../ui/format.js";
import { icon } from "../../ui/icons.js";
import { lawRefs } from "../../ui/lawrefs.js";

function when(duty) {
  if (!duty) return null;
  return h("p", { class: "send-when" }, [h("time", { datetime: duty.date, text: koreanDate(duty.date) }), h("b", { text: countdown(duty.date) })]);
}

function download(file) {
  if (!file) return null;
  const link = safeLink(file.href, "", { class: "btn btn-main", download: file.filename });
  link.append(icon("download", 16), h("span", { text: `양식 내려받기 (${file.format}, ${bytes(file.bytes)})` }));
  return link;
}

function line(row, duties, todayIso) {
  const read = (row.sections || []).length ? h("p", { class: "ref-links" }, [
    h("span", { class: "ref-name" }, [icon("guide", 14), h("span", { text: "해설서" })]),
    h("span", { class: "ref-list" }, row.sections.map((one) => h("a", { href: one.href, title: `${one.chapter}: ${one.title}`, text: one.title }))),
  ]) : null;
  const ways = [download(row.file), row.tool ? h("a", { href: row.tool.href }, [icon("next", 14), h("span", { text: row.tool.text })]) : null].filter(Boolean);
  return h("div", { class: "send-row" }, [
    h("dt", { text: row.title }),
    h("dd", {}, [
      row.duty ? when(occurrence(duties, row.duty, todayIso)) : null,
      h("p", { text: row.text }),
      ways.length ? h("p", { class: "send-ways" }, ways) : null,
      h("div", { class: "send-refs" }, [read, lawRefs(row.refs || [], "근거 조문")]),
    ]),
  ]);
}

// send는 역할의 '보낼 자료' 칸. 없는 역할이면 null.
export function sendBox(send, duties, todayIso) {
  if (!send || !(send.rows || []).length) return null;
  return h("section", { class: "prep-send", "aria-labelledby": "h-prep-send" }, [
    h("h2", { id: "h-prep-send", text: send.title }),
    h("p", { class: "prep-about", text: send.lead }),
    h("dl", { class: "send-list" }, send.rows.map((row) => line(row, duties, todayIso))),
  ]);
}
