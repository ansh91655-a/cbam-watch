// 사이트의 화면과 그 묶음. 머리글의 주 메뉴와 펼침 목록, 화면 안의 탭, 전체 메뉴, 바닥 메뉴, 안내 화면, 화면 찾기(검색)가 모두 이 표 하나를 따른다.
// 화면을 더하거나 묶음을 바꿀 때에는 여기를 고치고, index.html의 주 메뉴(처음 그릴 때 깜박이지 않게 적어 둔 것)를 맞춘다. 둘이 어긋나면 시험이 알린다(tests/test_nav.py).
// 화면 요소를 다루지 않으므로 node로 시험한다.

// 화면: 메뉴에 적는 이름(name), 길게 부를 때의 이름(title), 아이콘, 이용 안내에 놓는 삽화(art: assets/art의 이름), 한 줄 설명(about), 안내 화면에 싣는 설명(detail), 그 화면을 찾을 때 쓸 만한 말(words).
export const SCREENS = {
  home: { name: "최신 동향", icon: "home", about: "최근 변경 사항과 주요 소식", words: ["첫 화면", "home"] },
  news: { name: "소식", icon: "news", art: "news", about: "2025년 1월 이후 소식과 국문 요약", words: ["뉴스", "기사", "news"],
    detail: "CBAM 관련 소식을 주제별로 정리했습니다. 제목을 선택하면 국문 요약과 원문 링크를 확인할 수 있습니다." },
  toolkit: { name: "기업 활용 자료", icon: "toolkit", art: "toolkit", about: "지원사업, 교육, 매뉴얼, 서식과 상담 창구", words: ["기업", "지원", "지원사업", "컨설팅", "교육", "설명회", "매뉴얼", "양식", "서식", "헬프데스크", "상담", "발표자료", "국내 공지", "toolkit"],
    detail: "국내 기업이 활용할 수 있는 지원사업, 교육, 매뉴얼, 서식과 상담 창구를 모았습니다." },
  report: { name: "배출량 보고서 안내", title: "사업자 배출량 보고서 작성 안내", icon: "form", art: "report", about: "EU 공식 양식의 시트별 국문 안내와 자료 점검표", words: ["배출량 보고서", "배출량 보고서 양식", "양식", "엑셀", "시트", "사업자 보고서", "작성 방법", "점검표", "자료 점검표", "버블접근법", "template", "report", "operator emissions report"],
    detail: "제3국 사업자가 작성하는 EU 공식 배출량 보고서 양식을 시트별로 설명합니다. 품목별 입력 항목, 부문별 자료 점검표, 자주 묻는 질문을 함께 제공합니다." },
  rules: { name: "규제", icon: "legis", art: "rules", about: "규제별 현재 단계와 남은 절차", words: ["진행 상황", "진행 단계", "입법"],
    detail: "규제별 현재 단계와 연혁, 다음 절차를 정리했습니다." },
  procedure: { name: "입법 절차", title: "EU 입법 절차와 기관", icon: "procedure", art: "procedure", about: "EU 기관의 역할과 입법 단계", words: ["기관", "절차", "집행위원회", "이사회", "유럽의회", "3자 협상", "일반입법절차", "통상입법절차", "위임규정", "이행규정", "procedure"],
    detail: "EU 집행위원회, 유럽의회, EU 이사회의 역할과 입법 절차를 단계별로 설명합니다. 진행 중인 규제의 현재 단계도 함께 확인할 수 있습니다." },
  calendar: { name: "일정", icon: "calendar", art: "hb-cycle", about: "출처에 날짜가 명시된 일정과 법령상 의무 기한", words: ["달력", "기한", "마감", "calendar", "deadline"],
    detail: "신고 기한, 시행일 등 날짜가 정해진 일정을 모았습니다. 역할을 선택하면 해당하는 의무 일정만 확인할 수 있습니다." },
  roadmap: { name: "첫 신고 일정", title: "첫 CBAM 신고까지의 일정", icon: "roadmap", art: "roadmap", about: "역할별 첫 신고까지의 일정과 달력 파일", words: ["첫 신고", "신고 일정", "로드맵", "디데이", "달력 파일", "캘린더", "구글 캘린더", "아웃룩", "알림", "ics", "roadmap", "timeline"],
    detail: "역할을 선택하면 첫 CBAM 신고까지의 기간과 기한을 한눈에 확인할 수 있습니다. 필요한 일정은 달력 앱에 추가할 수 있는 파일로 내려받을 수 있습니다." },
  prepare: { name: "준비 목록", title: "역할별 준비 목록", icon: "checklist", art: "prepare", about: "역할별로 법령이 정한 이행 사항", words: ["준비", "체크리스트", "할 일", "역할", "신고인", "수입자", "사업자", "생산자", "검증기관", "checklist"],
    detail: "신고인·수입자, 제3국 사업자, 검증기관, 영국 수입자가 해야 할 일을 순서대로 정리했습니다. 항목마다 해설서, 근거 조문, 일정으로 연결됩니다." },
  cn: { name: "품목 코드 조회", icon: "search", art: "cn", about: "CN 코드로 CBAM 대상 여부 확인", words: ["품목", "대상 품목", "cn", "hs"],
    detail: "CN 코드를 입력하면 CBAM 대상 여부와 법령 근거를 확인할 수 있습니다." },
  sector: { name: "부문별 정보", icon: "steel", art: "hb-scope", about: "부문별 대상 품목, 안내 문서, 기본값, 소식", words: ["부문", "부문별", "품목별", "업종", "sector"],
    detail: "CBAM 대상 부문별로 대상 품목, EU 집행위원회 가이던스, 기본값, 소식을 한곳에 모았습니다." },
  price: { name: "인증서 가격", title: "CBAM 인증서 가격", icon: "price", art: "hb-price", about: "EU 집행위원회가 게시한 인증서 가격과 추세", words: ["가격", "price"],
    detail: "EU 집행위원회가 게시하는 CBAM 인증서 가격과 추세를 제공합니다." },
  calc: { name: "EU 비용 추정", title: "EU CBAM 인증서 비용 추정", icon: "emissions", art: "calc", about: "품목과 물량으로 추정하는 인증서 수와 비용", words: ["비용", "비용 추정", "추정", "계산", "계산기", "calculator", "cost"],
    detail: "품목, 물량, 연도를 입력하면 제출할 CBAM 인증서 수와 비용을 추정합니다. 법령의 기본값과 벤치마크로 계산하며, 실제배출량, 전구물질, 제3국에서 지불한 탄소가격을 입력해 비교할 수도 있는 참고용 추정입니다." },
  ukcalc: { name: "영국 비용 추정", title: "영국 CBAM 비용 추정", icon: "pound", art: "ukcalc", about: "2027년부터 적용되는 영국 CBAM의 세액 추정", words: ["영국", "영국 비용", "영국 cbam 비용", "영국 요율", "영국 기본값", "세액", "파운드", "uk", "uk cbam", "uk calculator"],
    detail: "품목, 물량, 수입 시기를 입력하면 영국 수입자가 납부할 CBAM 세액을 추정합니다. 영국 정부가 공표한 기본값과 분기별 요율로 계산하며, 실제배출량과 탄소가격 경감을 반영하고 EU CBAM과 비교할 수 있습니다." },
  countries: { name: "국가별 기본값", title: "국가별 기본값 비교", icon: "countries", art: "countries", about: "원산지 국가별 기본값과 인증서 수 비교", words: ["나라별", "국가별", "국가 비교", "나라 비교", "원산지", "기본값", "기본값 비교", "중국", "인도", "튀르키예", "베트남", "default values", "country"],
    detail: "품목을 선택하면 121개국의 내재배출량 기본값과 제품 1톤당 인증서 수를 비교할 수 있습니다. 대한민국 제품과 다른 국가 제품의 차이를 막대와 분포로 확인하고, 전체 표를 내려받을 수 있습니다." },
  handbook: { name: "해설서", title: "CBAM 해설서", icon: "guide", art: "handbook", about: "근거 조문과 함께 읽는 제도 해설", words: ["해설", "입문", "제도 설명", "handbook"],
    detail: "CBAM의 개념과 의무 주체, 기한, 절차를 순서대로 설명합니다. 절마다 근거 조문으로 연결됩니다." },
  terms: { name: "용어집", icon: "terms", art: "terms", about: "CBAM 용어의 국문 표기 기준", words: ["용어", "표기", "glossary"],
    detail: "CBAM 용어의 국문 표기와 설명을 찾아볼 수 있습니다." },
  about: { name: "이용 안내", icon: "who", art: "about", about: "사이트 구성과 이용 시 유의 사항", words: ["사이트 안내", "소개", "about"] },
  laws: { name: "규정 원문", icon: "law", art: "laws", about: "CBAM 법령·가이던스의 원문과 국문 번역", words: ["법령", "규정", "조문", "번역", "가이던스", "guidance", "regulation"],
    detail: "CBAM 법령과 EU 집행위원회 가이던스의 원문과 국문 번역을 문단별로 나란히 제공합니다. 개정 전후를 비교할 수 있고, 가이던스는 원문 PDF와 번역 PDF를 쪽별로 나란히 볼 수 있습니다." },
  docs: { name: "문서 자료실", icon: "file", art: "docs", about: "EU 집행위원회가 게시한 CBAM 문서", words: ["원문 대장", "자료실", "문서", "자료", "pdf", "내려받기", "다운로드", "download"],
    detail: "EU 집행위원회의 가이던스와 서식을 화면에서 바로 보거나 내려받을 수 있습니다." },
  feedback: { name: "의견 보내기", icon: "feedback", art: "feedback", about: "오류 신고, 자료 제보, 개선 의견", words: ["의견", "문의", "오류", "제보", "건의", "연락처", "메일", "feedback", "contact"],
    detail: "잘못된 내용, 누락된 소식과 자료, 개선이 필요한 점을 메일로 알려 주실 수 있습니다." },
};

// 주 메뉴의 묶음(차례대로). 묶음의 첫 화면이 주 메뉴를 눌렀을 때 열리는 화면이다. about은 전체 메뉴와 바닥 메뉴에 적는 한 줄이다.
export const GROUPS = [
  { key: "home", name: "최신 동향", views: ["home"] },
  { key: "news", name: "소식", views: ["news"] },
  { key: "toolkit", name: "기업 활용 자료", about: "지원사업, 교육, 서식과 배출량 보고서 안내", views: ["toolkit", "report"] },
  { key: "rules", name: "규제", about: "규제별 진행 단계와 입법 절차", views: ["rules", "procedure"] },
  { key: "calendar", name: "일정", about: "날짜가 정해진 일정, 첫 신고까지의 일정, 역할별 할 일", views: ["calendar", "roadmap", "prepare"] },
  { key: "goods", name: "품목·비용", about: "대상 품목 확인, EU·영국 비용 추정, 국가별 기본값", views: ["cn", "sector", "price", "calc", "ukcalc", "countries"] },
  { key: "handbook", name: "해설서", about: "제도 해설과 용어", views: ["handbook", "terms", "about"] },
  { key: "library", name: "원문·자료", about: "법령과 공식 문서의 원문", views: ["laws", "docs"] },
  { key: "feedback", name: "의견", views: ["feedback"] },
];

// 메뉴에 없는 화면이 어느 화면 아래인지: 소식 하나를 보는 화면은 '소식' 아래, 법령 하나를 보는 화면은 '규정 원문' 아래로 본다.
export const UNDER = { item: "news", law: "laws", changes: "laws", pdf: "laws" };

// 그 화면이 든 묶음. 메뉴에 없는 화면(색 변형, 검색)은 null.
export function groupOf(view) {
  const key = UNDER[view] || view;
  return GROUPS.find((group) => group.views.includes(key)) || null;
}

// 화면 하나를 메뉴에 싣는 꼴로: { view, href, name, title, icon, about, detail, words }
export function screen(view) {
  const one = SCREENS[view];
  return { view, href: `#${view}`, title: one.name, detail: "", ...one };
}

export const screensOf = (group) => group.views.map(screen);
// 메뉴에 실린 모든 화면(메뉴의 차례)
export const allScreens = () => GROUPS.flatMap(screensOf);
