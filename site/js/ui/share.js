// 공유 단추: 지금 화면을 링크로 보낸다. 손으로 만지는 기기에서는 그 기기의 공유 창(카카오톡, 메시지 등)을 열고, PC에서는 주소를 복사한다.
// 보내는 주소는 글마다의 쪽(share/address.js)이라 대화방에 그 글의 제목과 설명이 뜬다.
import * as data from "../data.js";
import { sharePath } from "../share/address.js";
import { copyText } from "./copy.js";
import { h } from "./dom.js";
import { icon } from "./icons.js";

const BACK_MS = 2400;
const NONE = new Set(["search", "design"]);   // 보낼 만한 내용이 없는 화면
const byTouch = () => typeof navigator.share === "function" && matchMedia("(pointer: coarse)").matches;

function addressOf(list) {
  const path = sharePath(location.hash, list);
  return path ? new URL(path, document.baseURI).href : location.href;
}

export function shareButton() {
  if (NONE.has(location.hash.slice(1).split("-")[0])) return null;
  let list = null;
  const ready = data.share().then((body) => { list = body; });   // 누른 뒤에 받기 시작하면 복사와 공유를 막는 브라우저가 있어 미리 받는다
  const words = h("span", { text: "공유" });
  const said = h("span", { class: "sr", role: "status" });
  const button = h("button", { type: "button", class: "share", title: "이 화면의 링크를 공유합니다" }, [icon("share", 15), words]);
  let timer = null;
  const tell = (text, state) => {
    words.textContent = text;
    said.textContent = text;
    button.dataset.state = state;
    clearTimeout(timer);
    timer = setTimeout(() => { words.textContent = "공유"; said.textContent = ""; delete button.dataset.state; }, BACK_MS);
  };
  button.addEventListener("click", async () => {
    if (!list) await ready;
    const url = addressOf(list);
    if (byTouch()) {
      try {
        await navigator.share({ title: document.title, url });
        return;
      } catch (error) {
        if (error && error.name === "AbortError") return;   // 공유 창을 닫은 것
      }
    }
    const done = await copyText(url);
    tell(done ? "링크를 복사했습니다" : "복사하지 못했습니다", done ? "done" : "failed");
  });
  return h("span", { class: "share-wrap" }, [button, said]);
}
