// 규제 화면의 맨 위 '한눈에 보기': 한 줄 풀이, 절차의 길, 핵심 수치, 다음 일정, 누구에게 무엇이 달라지는지. 글은 data/glance.json에서 온다.
import { toneOf } from "../../rules/stages.js";
import { h } from "../../ui/dom.js";
import { keepWhole } from "../../ui/format.js";
import { icon } from "../../ui/icons.js";
import { stepper } from "../../ui/stepper.js";
import { nextLine, stageMark } from "./parts.js";

const WHO = { maker: "steel", importer: "declare", uk: "pound", verifier: "verify" };

// 핵심 수치: 값은 크게, 무엇의 값인지와 조건은 그 아래에
export function factList(facts) {
  return h("dl", { class: "facts", "data-n": facts.length }, facts.map((fact) => h("div", {}, [
    h("dt", { text: fact.label }),
    h("dd", {}, [h("b", { text: keepWhole(fact.value) }), fact.note ? h("span", { text: fact.note }) : null]),
  ])));
}

function affected(who) {
  if (!who.length) return null;
  return h("div", { class: "who" }, [
    h("h3", { text: "대상별 의무와 영향" }),
    h("dl", {}, who.map((one) => h("div", {}, [h("dt", {}, [icon(WHO[one.role] || "who", 19), h("span", { text: one.name })]), h("dd", { text: one.text })]))),
  ]);
}

export function glancePanel(rule) {
  const short = rule.glance || { facts: [], who: [] };
  return h("section", { class: "glance", "data-tone": toneOf(rule), "aria-labelledby": "h-glance" }, [
    h("h2", { id: "h-glance", class: "sr", text: "한눈에 보기" }),
    h("div", { class: "glance-top" }, [
      h("p", { class: "rule-top" }, [stageMark(rule), h("span", { class: "rule-kind", text: rule.kind })]),
      short.gist ? h("p", { class: "glance-gist", text: short.gist }) : null,
      rule.path && rule.path.length ? stepper(rule.path, rule.at) : null,
    ]),
    short.facts.length ? factList(short.facts) : null,
    affected(short.who),
    h("div", { class: "glance-now" }, [h("h3", { text: "현재 상황" }), h("p", { class: "rule-status", text: rule.status }), nextLine(rule)]),
  ]);
}
