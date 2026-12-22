// 의견을 적고 보내는 칸: 종류, 관련 화면, 내용, 보내는 방법. 보낼 글과 링크는 message.js가 만든다.
// 이 사이트에는 글을 받아 두는 서버가 없다. 적은 글은 방문자의 메일로만 나가고, 화면을 옮겨 갔다 와도 남도록 이 창의 기억에만 둔다.
import { allScreens } from "../nav/map.js";
import { copyButton, copyText } from "../ui/copy.js";
import { h } from "../ui/dom.js";
import { icon } from "../ui/icons.js";
import { KINDS, kindOf, links, plain, SUBJECT_TAG } from "./message.js";
import { origin } from "./origin.js";

const HERE = "here";  // '방금 보던 화면'을 고른 값. 나머지 값은 화면의 이름(view)이다
const draft = { text: "" };

const place = (hash) => location.href.replace(/#.*$/, "") + hash;

function kindCards(state, sync) {
  return h("fieldset", { class: "fb-kinds" }, [h("legend", { text: "의견의 종류" }), ...KINDS.map((kind) => h("label", { class: "fb-kind" }, [
    h("input", { type: "radio", name: "fb-kind", value: kind.code, checked: kind === state.kind, onchange: () => { state.kind = kind; sync(); } }),
    h("span", { class: "chipicon" }, icon(kind.icon, 18)),
    h("span", { class: "fb-kind-name", text: kind.name }),
    h("span", { class: "fb-kind-about", text: kind.about }),
  ]))]);
}

function placeField(state, sync) {
  const seen = origin();
  const box = h("select", { id: "fb-from", onchange: () => { state.from = box.value; sync(); } }, [
    seen ? h("option", { value: HERE, text: `방금 보던 화면: ${seen.name}` }) : null,
    h("option", { value: "", text: "선택 안 함" }),
    ...allScreens().filter((one) => one.view !== "feedback").map((one) => h("option", { value: one.view, text: one.title })),
  ]);
  state.from = seen ? HERE : "";
  box.value = state.from;
  return h("label", { class: "field", for: "fb-from" }, [h("span", { text: "관련 화면" }), box]);
}

// 고른 화면의 이름과 주소: 의견에 붙인다
function placeOf(state) {
  if (state.from === HERE) return { name: origin().name, url: place(origin().hash) };
  const one = allScreens().find((screen) => screen.view === state.from);
  return one ? { name: one.title, url: place(one.href) } : null;
}

export function feedbackForm(address, code) {
  const state = { kind: kindOf(code), from: "" };
  const text = h("textarea", { id: "fb-text", rows: 8, "aria-describedby": "fb-tip" });
  text.value = draft.text;
  const told = h("p", { class: "fb-told", role: "status" });
  const mail = h("a", { class: "btn btn-main" }, [icon("mail", 16), h("span", { text: "메일 앱으로 보내기" })]);
  const gmail = h("a", { class: "btn", target: "_blank", rel: "noopener" }, [h("span", { text: "Gmail에서 쓰기" }), icon("out", 14)]);
  const copy = h("button", { class: "btn", type: "button" }, [icon("copy", 15), h("span", { text: "내용 복사" })]);
  let ways = null;
  const sync = () => {
    draft.text = text.value;
    text.placeholder = state.kind.hint;
    ways = links(address, state.kind, text.value, placeOf(state));
    mail.href = ways.mail.href;
    gmail.href = ways.gmail.href;
  };
  // 적은 것이 없으면 보내지 않고 내용 칸으로 돌려보낸다
  const written = (event) => {
    if (text.value.trim()) return true;
    event.preventDefault();
    told.textContent = "내용을 입력해 주세요.";
    text.focus();
    return false;
  };
  const whole = () => plain(state.kind, text.value, placeOf(state));
  const send = (way) => async (event) => {
    if (!written(event)) return;
    if (!ways[way].long) { told.textContent = "메일 쓰기 화면에서 내용을 확인한 뒤 보내 주세요."; return; }
    // 글이 길어 링크에 다 담지 못할 때: 메일을 여는 것은 링크에 맡기고, 적은 글은 복사해 둔다
    const done = await copyText(text.value.trim());
    told.textContent = done ? "내용이 길어 복사해 두었습니다. 열린 메일의 본문에 붙여넣어 주세요." : "내용이 길어 메일에 모두 담지 못했습니다. 내용을 선택해 직접 복사해 주세요.";
  };
  mail.addEventListener("click", send("mail"));
  gmail.addEventListener("click", send("gmail"));
  copy.addEventListener("click", async (event) => {
    if (!written(event)) return;
    told.textContent = (await copyText(whole())) ? "제목과 내용을 복사했습니다. 이용하시는 메일에 붙여넣어 아래 주소로 보내 주세요." : "복사하지 못했습니다. 내용을 선택해 직접 복사해 주세요.";
  });
  text.addEventListener("input", () => { told.textContent = ""; sync(); });
  const from = placeField(state, sync);
  sync();
  return h("section", { class: "panel fb-form", "aria-label": "의견 작성" }, [
    kindCards(state, sync),
    from,
    h("div", { class: "field" }, [h("label", { for: "fb-text", text: "내용" }), text]),
    h("p", { class: "fb-tip", id: "fb-tip", text: "개인정보나 회사의 영업비밀은 입력하지 마세요. 입력한 내용은 이 사이트에 저장되지 않고 메일로만 전달됩니다." }),
    h("div", { class: "fb-send" }, [mail, gmail, copy]),
    told,
    h("div", { class: "fb-address" }, [
      h("p", { text: `메일 앱이 열리지 않으면 내용을 복사해 아래 주소로 보내 주세요. 제목은 ${SUBJECT_TAG}으로 시작합니다.` }),
      h("div", { class: "feed-url" }, [
        h("input", { type: "text", readonly: true, value: address, "aria-label": "받는 주소", onfocus: (event) => event.target.select() }),
        copyButton(address, "주소 복사"),
      ]),
    ]),
  ]);
}
