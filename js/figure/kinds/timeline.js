// 때의 흐름: 기간(bands)마다 한 묶음이고, 그 안에 날짜가 붙은 일(marks)이 차례로 놓인다.
// 칸의 간격은 실제 기간의 길이와 비례하지 않는다(날짜를 글로 적어 둔다).
import { h } from "../../ui/dom.js";

// 묶음의 이름이 밝힌 해: "2027년"이나 "2026년 7월~8월"이면 "2027년 ", "2026년 ". 다른 이름("2026년분", 날짜로 적은 기간)이면 빈 글
export function bandYear(label) {
  const match = String(label || "").match(/^(\d{4}년)(?: \d{1,2}월(?:~\d{1,2}월)?)?$/);
  return match ? `${match[1]} ` : "";
}

// "2027-02-01" → "2027년 2월 1일". edge("부터", "까지")가 있으면 뒤에 붙인다.
// 묶음의 이름에 있는 해(year)는 되풀이하지 않는다. 좁은 칸에서 날짜가 두 줄로 갈라지지 않는다
export function whenText(mark, year = "") {
  let when = mark.when || "";
  if (mark.date) {
    const [y, month, day] = String(mark.date).split("-").map(Number);
    when = `${y}년 ${month}월 ${day}일`;
  }
  return `${year && when.startsWith(year) ? when.slice(year.length) : when}${mark.edge || ""}`;
}

function markNode(mark, year) {
  const when = whenText(mark, year);
  return h("li", { class: "fig-mark" }, [
    mark.date ? h("time", { datetime: mark.date, text: when }) : h("span", { class: "fig-when", text: when }),
    h("strong", { text: mark.label }),
    mark.text ? h("span", { class: "fig-text", text: mark.text }) : null,
  ]);
}

export function timeline(figure) {
  return h("div", { class: "fig-time" }, (figure.bands || []).map((band) => {
    const marks = band.marks || [];
    return h("div", { class: "fig-band", style: `--marks:${Math.max(marks.length, 1)}` }, [
      h("p", { class: "fig-band-head" }, [h("strong", { text: band.label }), band.text ? h("span", { text: band.text }) : null]),
      marks.length ? h("ol", { class: "fig-marks" }, marks.map((mark) => markNode(mark, bandYear(band.label)))) : null,
    ]);
  }));
}
