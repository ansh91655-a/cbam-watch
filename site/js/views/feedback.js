// 의견 보내기. 잘못된 내용, 빠진 자료, 개선할 점을 받는다. 주소의 값(#feedback-error)은 의견의 종류다(js/feedback/message.js의 KINDS).
// 받는 주소는 설정(site.config.json의 maker)에 둘로 나눠 둔 것을 잇는다. 설정이 없으면 보내는 칸 대신 알림을 보인다.
import * as data from "../data.js";
import { feedbackForm } from "../feedback/form.js";
import { band } from "../ui/band.js";
import { empty, fill, h } from "../ui/dom.js";
import { icon } from "../ui/icons.js";

const NOTES = [
  ["check", "작성 방법", ["잘못된 내용은 해당 문장과 수정할 내용을 함께 입력해 주세요.", "근거가 되는 원문의 조문이나 링크가 있으면 더 빨리 확인할 수 있습니다."]],
  ["support", "제도 문의", ["개별 기업의 신고, 산정, 계약에 관한 질문에는 답변해 드리지 않습니다."]],
];

function note([picture, title, lines], more = null) {
  return h("section", { class: "fb-note" }, [
    h("h2", {}, [h("span", { class: "chipicon" }, icon(picture, 17)), h("span", { text: title })]),
    ...lines.map((text) => h("p", { text })), more]);
}

export async function render(main, arg) {
  const { maker = {} } = await data.site();
  const address = maker.user && maker.host ? `${maker.user}@${maker.host}` : "";
  fill(main,
    band("의견 보내기", "잘못된 내용, 누락된 소식과 자료, 개선이 필요한 점을 알려 주세요.", null, "feedback"),
    h("div", { class: "fb" }, [
      address ? feedbackForm(address, arg) : empty("의견을 받을 주소가 설정되지 않았습니다."),
      h("aside", { class: "fb-side", "aria-label": "의견을 보내기 전에" }, [note(NOTES[0]), note(NOTES[1],
        h("p", {}, [h("a", { href: "#toolkit", text: "기업 활용 자료" }), h("span", { text: "의 상담 창구에서 정부 합동 헬프데스크에 문의할 수 있습니다." })]))]),
    ]),
  );
  return "의견 보내기";
}
