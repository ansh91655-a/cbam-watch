// 품목 코드 조회에서, 지금은 대상이 아닌 코드가 하류제품 확대 개정안에 들어 있는지를 알리는 칸.
// 목록은 유럽의회와 EU 이사회가 협상에서 합의한 문안의 부속서 I이다(tools/cn/agreed.py). 협상에서 빠진 코드도 알린다.
import { laterVerdict, verdict } from "../../cn/match.js";
import { adopted } from "../../cn/stage.js";
import { h, pill } from "../../ui/dom.js";

const LIMIT = 10; // 개정안의 품목을 한 번에 보여 주는 줄 수
const PARTY = { commission: "EU 집행위원회의 제안", council: "EU 이사회의 안" };
const live = (found) => ["in", "part", "mixed"].includes(found.state);

// 개정안의 단계에 따라 달라지는 말. 채택 단계에 들어가면 '합의 문안의 목록'이라고 스스로 바꿔 말한다.
function standing(rule) {
  const stage = (rule && rule.stage) || "";
  return adopted(rule)
    ? `이 개정안은 현재 '${stage}' 단계입니다. 아래는 채택 전에 합의된 문안의 목록이므로, 최종 목록은 유럽연합 관보에 게재된 원문에서 확인해 주세요.`
    : "유럽의회와 EU 이사회의 공식 채택이 남아 있어 아직 확정된 법령이 아닙니다.";
}

// 이 코드가 합의 문안에 어떻게 적혀 있는지
function where(later) {
  if (later.split) return `은 이 코드의 품목을 더 나눈 코드(${later.split.join(", ")})로 적고 있습니다`;
  return `에 이 코드${later.state === "mixed" ? "의 일부 하위 코드" : ""}가 포함되어 있습니다`;
}

// 합의 문안이 더하는 품목. now는 지금의 목록으로 낸 판정, parts는 품목 카드와 근거 줄을 그리는 함수들(views/cn.js)
function added(text, book, rule, now, parts) {
  const later = laterVerdict(text, book.proposed || []);
  const rows = later.rows.filter((row) => !now.rows.some((mine) => mine.entry.shown === row.entry.shown && mine.entry.sector === row.entry.sector));
  if (!live(later) || !rows.length) return null;
  return h("section", { class: "cn-later" }, [
    h("h3", {}, [h("span", { text: "대상 확대 개정안에 포함된 코드" }), pill((rule && rule.stage) || "개정안", "warn")]),
    h("p", { text: `유럽의회와 EU 이사회가 협상에서 합의한 하류제품 확대 개정안의 부속서 I${where(later)}. 합의 문안에 따르면 ${later.split ? "그 코드의 품목은 " : ""}2028년 1월 1일부터 CBAM 대상이 됩니다. ${standing(rule)}` }),
    h("div", { class: "cn-entries" }, rows.slice(0, LIMIT).map((hit) => parts.card(hit, true))),
    parts.exNote(rows.slice(0, LIMIT)),
    rows.length > LIMIT ? h("p", { class: "count", text: `이 밖에 ${rows.length - LIMIT}개가 더 있습니다. 코드를 더 입력하면 범위가 좁혀집니다.` }) : null,
    parts.basis(book.proposal, "근거: "),
  ]);
}

// 합의 문안이 품목의 이름 안에서 따로 뺀 코드(ex 8704 21에서 8704 21 39처럼)
function excepted(text, book, parts) {
  const found = verdict(text, book.proposed || []);
  if (found.state !== "excluded") return null;
  return h("section", { class: "cn-later" }, [
    h("h3", {}, [h("span", { text: "대상 확대 개정안에서 제외한 코드" }), pill("합의 문안의 제외 품목", "")]),
    h("p", { text: "유럽의회와 EU 이사회가 합의한 하류제품 확대 개정안의 부속서 I은 아래 품목을 대상에 더하면서 이 코드는 제외했습니다." }),
    h("div", { class: "cn-except" }, h("ul", {}, found.rows.map((hit) => parts.goods(hit.entry)))),
    parts.basis(book.proposal, "근거: "),
  ]);
}

function dropped(text, book, parts) {
  const found = verdict(text, book.dropped || []);
  if (!live(found)) return null;
  const from = [...new Set(found.rows.flatMap((hit) => hit.entry.from || []))].map((party) => PARTY[party]).filter(Boolean).join("과 ");
  return h("section", { class: "cn-later" }, [
    h("h3", {}, [h("span", { text: "협상에서 빠진 코드" }), pill("합의 문안에 없음", "")]),
    h("p", { text: `${from || "협상 중의 안"}에는 이 코드${found.state === "mixed" ? "의 일부 하위 코드" : ""}가 포함되어 있었으나, 유럽의회와 EU 이사회가 합의한 하류제품 확대 개정안의 목록에는 없습니다.` }),
    h("div", { class: "cn-except" }, h("ul", {}, found.rows.map((hit) => parts.goods(hit.entry)))),
    parts.basis(book.proposal, "근거: "),
  ]);
}

// 지금의 목록으로 대상이 아닌 코드에만 붙인다. 알릴 것이 없으면 빈 목록.
export function expansion(text, book, rule, now, parts) {
  if (["in", "part"].includes(now.state)) return [];
  const blocks = [added(text, book, rule, now, parts), excepted(text, book, parts), dropped(text, book, parts)].filter(Boolean);
  if (blocks.length) blocks.push(h("p", { class: "cn-basis" }, h("a", { href: "#rules-cbam-downstream", text: "이 개정안의 진행 상황과 기관별 입장 보기" })));
  return blocks;
}
