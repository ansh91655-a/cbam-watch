// 인용 복사: 문단과 조각(조, 절, 부속서)의 원문, 국문, 출처, 주소를 한 번에 복사하는 단추와 그 동작. 복사하는 글은 laws/cite.js가 만든다.
import { citeBlock, citePart } from "../../laws/cite.js";
import { lines } from "../../laws/lines.js";
import { copyText } from "../../ui/copy.js";
import { h } from "../../ui/dom.js";
import { icon } from "../../ui/icons.js";

const BACK_MS = 2000;    // 복사했다는 표시를 되돌리는 시간

// 조각을 통째로 인용하는 단추
export function partButton(part) {
  return h("button", { class: "law-cite-part", type: "button", "data-cite": part.id, title: "이 부분의 원문과 국문, 출처, 주소를 복사합니다" }, [icon("copy", 14), h("span", { text: "인용 복사" })]);
}

// 문단의 줄 끝에 다는 단추. 자판의 차례에는 넣지 않는다(문단마다 멈추면 화면을 다니기 어렵다). 자판으로는 조각 머리의 '인용 복사'를 쓴다.
export function rowButton(part) {
  return (line) => h("button", { class: "law-cite", type: "button", tabindex: "-1", "data-cite": `${part.id}.${line.at}`, "aria-label": "이 문단 인용 복사", title: "이 문단의 원문과 국문, 출처, 주소를 복사합니다" }, icon("copy", 14));
}

// 본문 안의 단추(data-cite가 "<조각>"이면 조각 전체, "<조각>.<차례>"이면 문단 하나)를 한곳에서 듣는다. said는 복사했는지를 화면 낭독기에 알리는 칸이다
export function wireCopy(body, act, said) {
  const base = `${location.origin}${location.pathname}`;
  body.addEventListener("click", async (event) => {
    const button = event.target instanceof Element ? event.target.closest("[data-cite]") : null;
    if (!button) return;
    const [partId, at] = button.dataset.cite.split(".");
    const part = act.parts.find((one) => one.id === partId);
    if (!part) return;
    const text = at === undefined ? citePart(act, part, base)
      : citeBlock(act, part, Number(at), base, lines(part).find((line) => line.at === Number(at)));   // 앞의 번호 줄과 뒤의 문장 부호까지 함께 인용한다
    const done = await copyText(text);
    said.textContent = done ? "인용문을 복사했습니다." : "복사하지 못했습니다.";
    button.dataset.state = done ? "done" : "failed";
    const words = button.querySelector("span");
    if (words) words.textContent = done ? "복사했습니다" : "복사하지 못했습니다";
    setTimeout(() => {
      delete button.dataset.state;
      if (words) words.textContent = "인용 복사";
      said.textContent = "";
    }, BACK_MS);
  });
}
