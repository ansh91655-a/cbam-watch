// 첫 화면의 큰 머리: 화면을 가득 채운 실제 사진 위에 제목을 두고, 네 장면(주요 소식, 인증서 가격, 입법 진행, 신고 기한)이 차례로 넘어간다.
// 장면에 적을 것은 home/scenes.js가 고르고, 넘기는 일은 ui/stage.js가 한다. 맨 아래 한 줄에는 새 소식이 한 줄씩 돌아가고 출처를 확인한 시각을 적는다.
import * as data from "../../data.js";
import { scenesOf } from "../../home/scenes.js";
import { h, unsplit } from "../../ui/dom.js";
import { today } from "../../ui/format.js";
import { icon } from "../../ui/icons.js";
import { widePhoto } from "../../ui/photo.js";
import { stage } from "../../ui/stage.js";
import { ticker } from "../../ui/ticker.js";

const TITLE = ["EU 탄소국경조정제도", "CBAM 규제 동향"];

function note(scene) {
  return [
    h("p", { class: "sn-when" }, [h("b", { text: scene.name }), h("span", { text: scene.when })]),
    h("p", { class: "sn-title" }, unsplit(scene.title)),
    scene.note ? h("p", { class: "sn-note", text: scene.note }) : null,
    h("a", { class: "sn-more", href: scene.href }, [h("span", { text: scene.more }), icon("next", 18)]),
  ];
}

// lead: 가장 중요한 소식, ordered: 첫 화면에 먼저 보일 차례로 놓은 소식(news/lead.js)
export function hero({ lead, ordered, book, rules, events }) {
  const scenes = scenesOf({ lead, dateOf: data.dateOf, book, rules, events, todayIso: today() });
  const show = stage(scenes.map((scene) => ({ key: scene.key, name: scene.name, fact: scene.fact, note: note(scene), picture: (eager) => widePhoto(scene.photo, eager) })));
  const root = h("section", { class: "hero bleed", "aria-label": "소개와 주요 현황" }, [
    show.pictures,
    h("div", { class: "hero-inner" }, [
      h("h1", {}, TITLE.map((line) => h("span", { class: "h1-line" }, h("span", { text: line })))),
      show.notes,
      show.bar,
    ]),
    h("div", { class: "hero-strip" }, h("div", { class: "strip-inner" }, [ticker(ordered), h("p", { class: "hero-fresh", "data-fresh": "" })])),
  ]);
  show.attach(root);
  return root;
}
