// '새 소식 받아 보기' 창. RSS가 무엇이고 주소를 어디에 넣는지 알려 주고, 주소를 복사하게 한다.
import { copyButton } from "./copy.js";
import { openDialog } from "./dialog.js";
import { h } from "./dom.js";

// [이름, 파일, 무엇이 들어오는가]
const FEEDS = [
  ["새 소식", "feed.xml", "새로 게시된 소식을 제공합니다."],
  ["규제 변경", "rules.xml", "규제의 단계나 연혁이 변경되면 제공합니다."],
];

function feedRow([name, file, about]) {
  const url = new URL(file, document.baseURI).href;
  return h("li", { class: "feed-row" }, [
    h("div", { class: "feed-text" }, [h("strong", { text: name }), h("span", { text: about })]),
    h("div", { class: "feed-url" }, [
      h("input", { type: "text", readonly: true, value: url, "aria-label": `${name} 주소`, onfocus: (event) => event.target.select() }),
      copyButton(url, "주소 복사"),
    ]),
  ]);
}

export function openSubscribe() {
  return openDialog("새 소식 받아 보기", [
    h("p", { text: "RSS 주소를 구독 앱이나 협업 도구에 등록하면 사이트를 방문하지 않아도 새 소식을 받을 수 있습니다." }),
    h("ul", { class: "feed-list" }, FEEDS.map(feedRow)),
    h("div", { class: "sheet-note" }, [
      h("p", { text: "등록 방법" }),
      h("ul", {}, [
        h("li", { text: "RSS 구독 앱(Feedly, Inoreader 등): 구독 추가 화면에 주소를 입력합니다." }),
        h("li", {}, ["Slack: RSS 앱을 추가한 뒤 소식을 받을 채널에 ", h("code", { text: "/feed subscribe 주소" }), "를 보냅니다."]),
        h("li", { text: "메일: RSS를 메일로 전달하는 서비스(Blogtrottr, Feedrabbit 등)에 RSS 주소와 메일 주소를 입력합니다." }),
      ]),
    ]),
    h("p", { class: "count", text: "주소를 브라우저에서 바로 열면 XML 형식의 데이터가 표시됩니다. 이 사이트는 메일을 직접 발송하지 않으며, 위의 앱과 서비스는 이 사이트와 관계없는 외부 서비스입니다." }),
  ]);
}
