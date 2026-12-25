// 업무별 바로가기: 처음 온 사람이 무엇부터 보면 되는지를 사진 네 칸으로 알려 주고, 그 아래에 품목 코드 조회를 붙인다.
import { h } from "../../ui/dom.js";
import { icon } from "../../ui/icons.js";
import { tallPhoto } from "../../ui/photo.js";
import { lookupBar } from "./lookup.js";
import { section } from "./section.js";

const WAYS = [
  { href: "#handbook", photo: "handbook", title: "CBAM 제도 이해", text: "해설서에서 제도의 구조와 절차를 확인합니다." },
  { href: "#cn", photo: "cn", title: "대상 품목 확인", text: "CN 코드로 대상 여부와 근거를 조회합니다." },
  { href: "#calc", photo: "calc", title: "인증서 비용 추정", text: "품목과 물량으로 인증서 수와 비용을 추정합니다." },
  { href: "#prepare-operator", photo: "prepare", title: "역할별 할 일과 기한", text: "한국 생산기업, EU 수입자, 검증기관이 할 일을 확인합니다." },
];

export function ways() {
  return section("ways", { id: "h-ways", title: "업무별 바로가기" }, [
    h("div", { class: "ways" }, [
      ...WAYS.map((way) => h("a", { class: "way", href: way.href }, [
        tallPhoto(way.photo),
        h("span", { class: "way-text" }, [h("b", { text: way.title }), h("span", { text: way.text })]),
        icon("next", 20),
      ])),
      lookupBar(),
    ]),
  ]);
}
