// 화면 모듈을 받는 동안, 주소에 적힌 화면이 쓸 자료와 머리 사진을 먼저 받기 시작한다. 그러지 않으면 모듈을 다 받은 뒤에야 자료를 부르고, 자료를 다 받은 뒤에야 사진을 부른다.
// 화면이 그려지기 전에 돌아야 하므로 모듈이 아닌 보통 스크립트이고, 배포할 때는 index.html 안에 적힌다(tools/publish/bundle/inline.py).
// index.html에서는 꾸밈 파일의 줄 뒤에 둔다. 브라우저는 앞의 꾸밈 파일을 다 받은 뒤에 이 스크립트를 돌리므로, 자료와 사진이 꾸밈 파일과 회선을 다투어 첫 화면이 늦게 뜨는 일이 없다.
// 받기 시작한 자료는 js/data.js가 꺼내 쓴다. 화면이 쓰지 않는 것을 적으면 헛되이 받으므로, 적은 것을 화면이 다 쓰는지 화면 점검이 본다(tools/sitecheck/checks/early.mjs).
(function () {
  var ALWAYS = "site topics";
  var WIDE = /^(law|changes|pdf)$/;   // 본문을 넓게 쓰는 화면(스스로 body의 data-wide를 켠다)
  // 화면마다: 자료의 이름들, 머리 사진(photo/where.js와 같은 id), 값이 없는 주소에서만 쓰는 자료. 값이 붙은 주소(#rules-uk)는 사진이 달라질 수 있어 자료만 받는다
  var NEEDS = {
    home: ["items events digests prices regulations toolkit", "busan"],
    news: ["items", "papers"],
    toolkit: ["items toolkit", "consult"],
    report: ["report/guide report/sheets", "chimneys"],
    item: ["items"],
    rules: ["regulations items procedures", "chamber"],
    procedure: ["procedures regulations", "parliament"],
    price: ["prices figures", "euro"],
    calc: ["calc factor prices figures", "calculator"],
    ukcalc: ["ukcalc calc factor prices figures", "fivepound"],
    countries: ["countries calc factor figures", "globe"],
    calendar: ["events duties refs roadmap figures", "yearcalendar"],
    roadmap: ["roadmap duties events prepare refs", "duedate"],
    prepare: ["prepare duties refs figures", "checklist"],
    docs: ["documents figures", "files"],
    laws: ["laws/index laws/pdf laws/maps figures", "library"],
    qa: ["qa refs", "consult"],
    law: ["laws/index laws/pdf refs"],
    terms: ["terms refs figures", "library"],
    cn: ["cn regulations figures", "yard"],
    sector: ["sectors duties routes"],
    handbook: ["handbook", "ijmuiden", "figures"],
  };
  var place = /^#([a-z]+)(?:-([^.]*))?/.exec(location.hash) || ["", "home"];
  var view = place[1] === "main" ? "home" : place[1];
  var need = NEEDS[view] || [""];
  document.documentElement.setAttribute("data-opening", view === "home" ? "home" : WIDE.test(view) ? "wide" : "view");   // 여는 동안의 빈 틀(css/opening.css)

  var early = {};
  var names = [ALWAYS, need[0], place[2] ? "" : need[2] || ""];
  if (view === "law" && /^[0-9A-Za-z-]+$/.test(place[2] || "")) names.push("laws/" + place[2]);
  names.join(" ").split(" ").forEach(function (name) {
    if (!name) return;
    early[name] = fetch("data/" + name + ".json", { cache: "no-cache" });
    early[name].catch(function () {});   // 받지 못한 까닭은 꺼내 쓰는 쪽이 다룬다
  });
  window.CBAM_EARLY = early;

  if (!need[1] || place[2]) return;
  // 화면이 고를 사진과 같은 것을 받는다. 조건은 photo/size.js의 PHONE, BIG과 같다
  var home = view === "home";
  var phone = window.matchMedia("(max-width: 700px)").matches;
  var big = window.matchMedia(home ? "(min-width: 1921px), (min-width: 1600px) and (min-resolution: 1.4dppx)" : "(min-width: 1921px), (min-width: 1200px) and (min-resolution: 1.4dppx)").matches;
  var link = document.createElement("link");
  link.rel = "preload";
  link.as = "image";
  link.setAttribute("fetchpriority", "high");
  link.href = "assets/photos/" + need[1] + (phone ? (home ? "-tall" : "-narrow") : (home ? "-hero" : "-band") + (big ? "big" : "")) + ".webp";
  document.head.appendChild(link);
})();
