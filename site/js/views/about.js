// 안내. 이 사이트에서 볼 수 있는 것과 이용할 때 알아 둘 점을 적는다. 문구는 이 파일 한 곳에서만 정한다.
import * as data from "../data.js";
import { GROUPS, screensOf } from "../nav/map.js";
import { art } from "../ui/art.js";
import { band } from "../ui/band.js";
import { fill, h } from "../ui/dom.js";
import { icon } from "../ui/icons.js";
import { groupTabs } from "../ui/tabs.js";
import { credits } from "./about/credits.js";

// 메뉴의 묶음과 그 화면들. 이름과 설명(detail)은 화면의 묶음을 적은 표(js/nav/map.js)에 있고, 설명이 있는 화면만 싣는다.
const MENU = GROUPS.map((group) => ({ ...group, screens: screensOf(group).filter((one) => one.detail) })).filter((group) => group.screens.length);

// 새 소식 받아 보기를 열어 둔 동안에만 보이는 안내
const SUBSCRIBE = ["news", "새 소식 받아 보기", [
  "RSS 리더에 이 사이트의 구독 주소를 등록하면 새 소식과 규제 변경 사항을 받아 볼 수 있습니다. 화면 아래의 '새 소식 받아 보기(RSS)'에서 주소와 등록 방법을 확인할 수 있습니다.",
]];

const SECTIONS = [
  ["who", "운영 주체", [
    "개인이 운영하는 비공식 사이트입니다. 유럽연합(EU)과 그 기관의 공식 사이트가 아니며, 그 기관들과 관계가 없습니다.",
  ]],
  ["limits", "이용 시 유의 사항", [
    "요약과 번역은 참고 자료이며 오류가 있을 수 있습니다. 모든 소식에 원문 링크를 제공하니 정확한 내용은 원문에서 확인해 주세요.",
    "규정 원문의 국문은 이 사이트의 비공식 번역입니다. 법적 효력은 유럽연합 관보에 게재된 원문에만 있습니다.",
    "신고, 산정, 계약 등 책임이 따르는 업무에는 반드시 원문과 관할당국의 안내를 확인해 주세요.",
    "이 사이트의 내용은 법률 자문이 아닙니다.",
  ]],
  ["reuse", "자료 출처와 이용 조건", [
    "EU 기관의 공식 자료는 출처를 밝히고 재이용합니다. 민간 기업, 협회, 유료 매체의 자료는 제목에서 확인되는 사실과 링크만 제공합니다.",
    "소식 카드의 미리보기 이미지 중 원문 화면이나 문서 첫 장을 축소한 것은 EU 기관과 영국 정부(Open Government Licence v3.0)의 자료입니다. 그 밖의 소식에는 이 사이트가 자체 제작한 이미지를 사용합니다.",
    "원문의 저작권과 재이용 조건은 각 출처를 따릅니다.",
  ]],
];

function guide(one) {
  return h("a", { class: "guide-card", href: one.href }, [
    art(one.art, { className: "guide-art" }),
    h("span", { class: "guide-text" }, [h("strong", { text: one.title }), h("span", { text: one.detail })]),
  ]);
}

function screens() {
  return h("section", { class: "stack", "aria-labelledby": "h-screens" }, [
    h("h2", { id: "h-screens", text: "사이트 구성" }),
    h("div", { class: "guide" }, MENU.map((group) => h("section", { class: "guide-group", "aria-labelledby": `h-guide-${group.key}` }, [
      h("h3", { id: `h-guide-${group.key}`, text: group.name }),
      h("div", { class: "guide-cards" }, group.screens.map(guide)),
    ]))),
  ]);
}

function section([key, title, paragraphs]) {
  return h("section", { class: "panel about-card" }, [
    h("h2", {}, [h("span", { class: "chipicon" }, icon(key, 20)), h("span", { text: title })]),
    ...paragraphs.map((text) => h("p", { text })),
  ]);
}

export async function render(main) {
  const features = (await data.site()).features || {};
  const sections = features.subscribe ? [...SECTIONS.slice(0, 2), SUBSCRIBE, ...SECTIONS.slice(2)] : SECTIONS;
  fill(main,
    band("이용 안내", "사이트 구성과 이용 시 유의 사항입니다.", groupTabs("about"), "about"),
    screens(),
    h("div", { class: "about-grid" }, sections.map(section)),
    credits(),
  );
}
