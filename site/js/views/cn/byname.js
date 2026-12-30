// 품목 코드 조회에서 품목명을 넣었을 때의 목록: 이름이 맞는 코드와 그 코드가 대상인지를 한 줄씩 보이고, 누르면 그 코드의 화면으로 간다(뒤로 가면 이 목록으로 돌아온다).
import { codeHref, findGoods, instead, LIMIT } from "../../cn/find.js";
import { STATE, spaced } from "../../cn/names.js";
import { h, pill } from "../../ui/dom.js";
import { goodName } from "../../ui/goodname.js";

function mark(row) {
  if (row.later) return pill("확대 개정안의 품목", "warn");
  const [name, tone] = STATE[row.state];
  return pill(name, tone);
}

const line = (row, word) => h("li", {}, h("a", { href: codeHref(row.code, word) }, [h("span", { class: "cn-code", text: row.head ? spaced(row.code) : row.shown }), goodName(row), mark(row)]));

// text: 넣은 말, book: data/cn.json
export function byName(text, book) {
  let rows = findGoods(text, book);
  const other = rows.length ? "" : instead(text, book);   // 맞는 이름이 없으면 넣은 말의 끝에 든 업계 용어로 다시 찾는다("육각볼트" → "볼트")
  if (other) rows = findGoods(other, book);
  if (!rows.length) {
    return h("p", { class: "cn-hint", text: `'${text.trim()}'에 해당하는 품목명이 없습니다. 품목명으로 검색되지 않는 품목도 CBAM 대상일 수 있으므로, HS 코드의 앞 4자리 이상을 입력하여 대상 여부를 확인해 주세요.` });
  }
  const list = h("ul", { class: "cn-named-list" }, rows.slice(0, LIMIT).map((row) => line(row, other || text)));
  const rest = rows.slice(LIMIT);
  const more = rest.length ? h("button", { type: "button", class: "btn cn-named-more", text: `나머지 ${rest.length}개 보기`, onclick: () => {
    const added = rest.map((row) => line(row, other || text));
    list.append(...added);
    more.remove();
    added[0].querySelector("a").focus();
  } }) : null;
  return h("div", { class: "cn-named" }, [
    h("p", { class: "cn-hint", text: `${other ? `'${text.trim()}'에 해당하는 품목명이 없어 '${other}' 검색 결과를 표시합니다. ` : ""}입력한 단어가 품목명이나 관련 용어에 포함된 품목 ${rows.length}개입니다. 실제 제품의 코드와 다를 수 있으므로 코드를 선택하여 품목의 범위를 확인해 주세요.` }),
    list, more,
  ]);
}
