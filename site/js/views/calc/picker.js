// 품목 고르기. CN 코드나 품목명(국문, 영문)으로 찾아 하나를 고른다. 국문 이름은 참고 번역이고 영문은 법령의 표에 적힌 그대로다.
import { instead, search } from "../../calc/compute.js";
import { h } from "../../ui/dom.js";
import { goodName } from "../../ui/goodname.js";
import { icon } from "../../ui/icons.js";

export const SECTOR = { cement: "시멘트", fertilisers: "비료", steel: "철강", aluminium: "알루미늄", hydrogen: "수소" };
const SECTOR_ICON = { cement: "cement", fertilisers: "fertilisers", steel: "steel", aluminium: "aluminium", hydrogen: "hydrogen" };
const EXAMPLES = ["72081000", "72104900", "73063077", "76061292", "25232900", "31021019"];
const LIMIT = 8;  // 찾은 품목을 한 번에 보여 주는 줄 수
// 그 품목의 대상 여부, 기본값과 벤치마크, 일정, 근거 조문을 모은 화면
const MORE = (good) => ({ href: `#cn-${good.code}`, text: "품목 종합 정보 보기" });

export function spaced(code) {
  return String(code).replace(/^(\d{4})(\d{2})(\d{2})$/, "$1 $2 $3");
}

export function goodLine(good) {
  return [
    h("span", { class: "cn-code", text: spaced(good.code) }),
    goodName(good, "span", "calc-good-text"),
    h("span", { class: "pill", text: SECTOR[good.sector] || good.sector }),
  ];
}

// 고른 품목을 보여 주는 칸. '품목 변경'을 누르면 onPick(null)을 부른다. more: 품목 이름 아래에 둘 링크({ href, text })나 null
function chosenCard(good, onPick, more) {
  return h("div", { class: "calc-chosen" }, [
    h("span", { class: "chipicon" }, icon(SECTOR_ICON[good.sector] || "file", 20)),
    h("div", { class: "calc-chosen-body" }, [
      h("p", {}, [h("span", { class: "cn-code", text: spaced(good.code) }), h("span", { class: "pill", text: SECTOR[good.sector] || good.sector })]),
      goodName(good, "p", "calc-good-text"),
      more ? h("p", { class: "calc-chosen-more" }, h("a", more)) : null,
    ]),
    h("button", { type: "button", class: "btn calc-change", onclick: () => onPick(null), text: "품목 변경" }),
  ]);
}

// 찾는 칸과 찾은 품목의 줄들. 품목을 누르면 onPick(품목)을 부른다. 품목 고르기와 전구물질 더하기가 함께 쓴다.
// options: { id(찾는 칸의 id), label(칸의 이름), placeholder, typed(찾는 칸에 미리 넣어 둘 글) }. 돌려주는 것: [찾는 칸, 알림 글, 찾은 줄들]
export function finder(goods, onPick, { id, label, placeholder, typed = "" }) {
  const list = h("ul", { class: "calc-hits" });
  const status = h("p", { class: "count", "aria-live": "polite" });
  const input = h("input", { id, type: "search", autocomplete: "off", placeholder, value: typed || null });
  const show = () => {
    const asked = input.value.trim();
    let hits = search(goods, asked, LIMIT + 1);
    const other = asked && !hits.length ? instead(goods, asked) : "";   // 맞는 품목이 없으면 넣은 말의 끝에 든 업계 용어로 다시 찾는다
    if (other) hits = search(goods, other, LIMIT + 1);
    const lead = other ? `'${asked}'에 해당하는 품목이 없어 '${other}' 검색 결과를 표시합니다. ` : "";
    list.replaceChildren(...hits.slice(0, LIMIT).map((good) => h("li", {}, h("button", { type: "button", class: "calc-hit", onclick: () => onPick(good) }, goodLine(good)))));
    status.textContent = !asked ? "" : !hits.length ? "일치하는 품목이 없습니다. 다른 품목명이나 CN 코드의 앞 4자리를 입력해 주세요." : lead + (hits.length > LIMIT ? `상위 ${LIMIT}개를 표시합니다. 더 입력하면 범위가 좁혀집니다.` : `${hits.length}개를 찾았습니다.`);
    return hits;
  };
  // 하나로 좁혀졌을 때만 Enter로 바로 고른다. 여럿이면 첫 줄로 초점을 옮겨 고르게 한다
  const enter = (event) => {
    event.preventDefault();
    const hits = show();
    if (hits.length === 1) onPick(hits[0]);
    else if (hits.length) list.querySelector("button").focus();
  };
  input.addEventListener("input", show);
  if (typed) show();
  const form = h("form", { class: "calc-search", role: "search", onsubmit: enter }, [
    h("label", { class: "field", for: id }, [h("span", { text: label }), input]),
  ]);
  return [form, status, list];
}

// goods: 품목 목록, chosen: 고른 품목(없으면 찾는 칸을 보여 준다), onPick(품목 또는 null), typed: 찾는 칸에 미리 넣어 둘 글
// options: { id(찾는 칸의 id), label(칸의 이름), examples(예시로 둘 코드들), more(고른 품목에 붙일 링크를 돌려주는 함수) }
export function picker(goods, chosen, onPick, typed = "", { id = "calc-q", label = "품목(CN 코드 8자리 또는 품목명)", examples = EXAMPLES, more = MORE } = {}) {
  if (chosen) return chosenCard(chosen, onPick, more(chosen));
  const [form, status, list] = finder(goods, onPick, { id, label, placeholder: "예: 7208 10 00 또는 볼트", typed });
  const known = examples.map((code) => goods.find((good) => good.code === code)).filter(Boolean);
  return h("div", { class: "calc-picker" }, [
    form,
    h("p", { class: "cn-examples" }, [h("span", { text: "예시" }), ...known.map((good) => h("button", { type: "button", class: "pill", text: spaced(good.code), title: good.ko || good.text, onclick: () => onPick(good) }))]),
    status,
    list,
  ]);
}
