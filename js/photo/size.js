// 사진의 쓰임새와 크기(너비, 높이). 사진 파일은 tools/photos/shapes.py의 같은 값으로 만든다.
export const SIZE = { hero: [2000, 1125], herobig: [2880, 1216], tall: [900, 1200], band: [2000, 620], bandbig: [2880, 620], narrow: [900, 620], card: [720, 450], cardbig: [1200, 750] };

// 화면 너비를 다 채우는 두 꼴이 화면에 따라 바뀌는 조건과 그때의 꼴. 머리 사진을 먼저 받아 두는 js/early.js에도 같은 조건이 적혀 있다(같은지는 tests/test_early.py가 본다).
// 큰 화면은 너비로도, 배율(노트북과 고해상도 모니터)로도 가린다. 2,000px 사진이 늘어나 흐려지기 시작하는 곳부터 큰 것을 준다
export const PHONE = "(max-width: 700px)";
export const BIG = { hero: "(min-width: 1921px), (min-width: 1600px) and (min-resolution: 1.4dppx)", band: "(min-width: 1921px), (min-width: 1200px) and (min-resolution: 1.4dppx)" };
export const INSTEAD = { hero: [[PHONE, "tall"], [BIG.hero, "herobig"]], band: [[PHONE, "narrow"], [BIG.band, "bandbig"]] };
