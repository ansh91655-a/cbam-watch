// 기업 활용 자료 하나의 조각: 이름, 한 줄 설명, 상태, 이어 주는 메뉴, 그리고 지난 자료의 짧은 줄. 지금 쓸 수 있는 자료의 칸은 tile.js가 그린다.
import { h, safeLink } from "../ui/dom.js";
import { day } from "../ui/format.js";
import { icon } from "../ui/icons.js";

const SHORT = 130;  // 설명의 길이. 넘으면 문장의 끝에서 끊는다

// 이름 아래에 적는 설명: 자료에 적어 둔 한 줄 설명(about)이 있으면 그것을, 없으면 요약의 앞 문장들을 쓴다.
// 제목이 곧 내용인 자료의 요약은 게시된 날과 곳을 되풀이할 뿐이라 적지 않는다.
export function gist(item) {
  if (item.about) return item.about;
  if (item.brief || !item.summary) return "";
  let text = "";
  for (const sentence of String(item.summary).match(/[^.]+(?:\.(?!\s|$)[^.]*)*\.?\s*/g) || []) {
    if (text && (text + sentence).trim().length > SHORT) break;
    text += sentence;
  }
  return text.trim();
}

// 자료의 이름. 누르면 원문으로 간다(바깥으로 나간다는 표시를 붙인다).
export function toolName(item) {
  const name = item.name || item.title;
  const link = safeLink(item.link, name);
  if (!link) return h("span", { text: name });
  link.append(icon("out", 14));
  return link;
}

// 이 사이트에 그 자료를 설명하는 메뉴가 있으면(소식의 guide) 그리로 잇는다
export const guideLink = (item, attrs = {}) => (item.guide ? h("a", { href: item.guide.href, ...attrs }, [icon("next", 14), h("span", { text: item.guide.text })]) : null);

export const state = (label, open) => (label ? h("span", { class: "tool-state", "data-open": open ? "" : null, text: label }) : null);
const when = (item) => (item.published ? h("time", { datetime: day(item.published), text: day(item.published) }) : null);

export function pastRow({ item, label }) {
  return h("li", {}, [when(item), h("span", { class: "tool-name" }, toolName(item)), state(label, false)]);
}
