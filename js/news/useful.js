// 국내 기업의 실무에 바로 닿는 소식인가. 신고, 배출량 산정, 검증, 가격, 국내 동향의 소식과, 공식 안내서, 기업 활용 자료에 든 소식,
// 원문이 기업에 미치는 영향을 밝힌 소식이 그렇다. 입법 절차의 한 단계나 다른 나라의 제도 소식은 그보다 뒤에 놓는다.
// 제목이 곧 내용인 한 줄 소식은 읽을 것이 없으므로 앞세우지 않는다. 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_lead.py).
const WORK = new Set(["korea", "declare", "emissions", "verify", "price"]);
const GUIDE = new Set(["가이던스", "가격"]);

export const isUseful = (item) => Boolean(item) && !item.brief && (Boolean(item.use) || Boolean(item.impact) || GUIDE.has(item.kind) || WORK.has(item.topic));
