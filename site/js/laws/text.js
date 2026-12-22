// 문단의 글 한 줄을 화면 요소로 그린다. 번호(항, 호)는 글에서 떼어 왼쪽 칸에 놓고, 첨자와 기울임, 기호 그림을 제자리에 넣는다.
import { h, safeLink } from "../ui/dom.js";
import { pieces } from "./pieces.js";

// 겹친 꼴은 바깥 것부터 감싼다
const TAGS = [["hit", "mark"], ["gloss", "span"], ["b", "b"], ["i", "i"], ["ref", "span"], ["sub", "sub"], ["sup", "sup"]];

// 주소에는 띄어쓰기가 없어, 그냥 두면 줄 끝에서 부호 하나만 다음 줄로 넘어가기도 한다. 빗금 뒤에서 줄이 바뀌게 한다(글자는 그대로다)
function address(text) {
  const link = safeLink(text, "");
  if (!link) return text;
  link.append(...text.split(/(?<=[^/:]\/)/).flatMap((part, at) => (at ? [h("wbr"), part] : [part])));
  return link;
}

function wrapped(text, names) {
  if (names.includes("link")) return address(text);
  return TAGS.filter(([name]) => names.includes(name)).reduceRight((inner, [name, tag]) => h(tag, { class: ["gloss", "ref"].includes(name) ? `law-${name}` : null }, inner), text);
}

// 크기는 원문에 적힌 값이다(파일의 화소 수는 그보다 크다). 좁은 화면에서는 폭에 맞춰 줄어든다
export function picture([file, width, height], folder, name, kind) {
  return h("img", { class: kind, src: `${folder}/${file}`, alt: name, loading: "lazy", decoding: "async", style: `width:${width}px;aspect-ratio:${width}/${height}` });
}

// 글 한 줄의 자식들. look은 { styles, pictures }(그 말에서의 자리), folder는 그림이 든 곳이다
export function drawn(text, { look = {}, needles = [], from = 0, folder = "", glossed = false } = {}) {
  return pieces(text, { ...look, needles, from, glossed }).map((piece) => (piece.picture
    ? picture(piece.picture, folder, "원문의 기호", "law-sym") : wrapped(piece.text, piece.names)));
}
