// 자료 하나가 무엇인지: 표지 그림의 모양(form)과 종류의 이름(name). 이름은 자료의 제목에 있는 말만 쓴다(파일의 꼴을 어림해 적지 않는다).
// 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_toolkit_view.py).

// 위에서부터 보고 처음 걸리는 것을 쓴다. 모양: book 책자, sheet 표, slides 발표자료, video 영상, notice 공고와 안내, law 법령
const WORDS = [
  [/녹음/, "video", "녹음"], [/영상/, "video", "영상"], [/녹화|웨비나/, "video", "웨비나"], [/발표 ?자료/, "slides", "발표자료"],
  [/팩트시트/, "notice", "팩트시트"], [/사례집/, "book", "사례집"], [/핸드북/, "book", "핸드북"], [/해설서/, "book", "해설서"],
  [/매뉴얼/, "book", "매뉴얼"], [/가이드북/, "book", "가이드북"], [/가이던스/, "book", "가이던스"], [/가이드라인/, "book", "가이드라인"], [/가이드/, "book", "가이드"], [/Q&A/, "book", "Q&A"],
  [/번역서/, "law", "번역서"], [/엑셀/, "sheet", "엑셀"], [/연계표/, "sheet", "연계표"], [/비교표/, "sheet", "비교표"], [/양식|서식/, "sheet", "양식"], [/환율/, "sheet", "환율"], [/기본값 자료/, "sheet", "기본값"], [/목록/, "sheet", "목록"],
];
// 제목의 말로 알 수 없을 때 묶음마다 쓰는 것
const OTHERS = { support: ["notice", "안내"], training: ["notice", "안내"], manual: ["book", "안내서"], form: ["sheet", "자료"], slides: ["slides", "발표자료"], monthly: ["notice", "월간 동향"], lawko: ["law", "법령"] };

export function kindOf(item) {
  if (item.use === "support") return { form: "notice", name: /모집/.test(item.name || item.title) ? "모집 공고" : "안내" };
  if (item.use === "lawko") return /분석/.test(item.title) ? { form: "book", name: "분석 자료" } : { form: "law", name: "국문 번역" };
  const [, form, name] = WORDS.find(([word]) => word.test(item.name || item.title || "")) || [null, ...(OTHERS[item.use] || ["notice", "자료"])];
  return { form, name };
}
