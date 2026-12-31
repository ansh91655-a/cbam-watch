// 규정과 안내 문서의 글에 적힌 주소 찾기. [시작, 끝, 이을 주소]의 목록을 돌려준다. 화면 요소를 다루지 않으므로 node로 시험한다(tests/test_lawlines.py).

// 글에 적힌 주소(각주의 ELI 따위). 끝의 문장 부호와 뒤에 붙은 조사는 주소가 아니다. 이용 안내서가 입력 방법을 보이려고 적은 것은 잇지 않는다:
// 도메인이 없는 토막("https://www.로 시작")과 예시로 비워 둔 도메인(example.com, RFC 2606)
// 주소 안에서 여닫은 괄호("…nomenclature_(CN)")는 주소로 읽고, 주소를 묶은 괄호("(http://…/oj)")는 읽지 않는다
const ADDRESS = /https?:\/\/(?!(?:www\.)?example\.(?:com|org|net)\b)(?=[\w.-]*\w\.[a-z]{2,})(?:[^\s()<>‘’“”"가-힣]|\([^\s()<>‘’“”"가-힣]*\))+/gi;

// 원문에 적힌 그대로는 열리지 않는 주소: [글에 적힌 꼴, 이을 주소]. 바깥 링크 점검(collected/links.json)이 '글에 인용된 주소'로 찾은 것을 보고 적는다.
// 원문 PDF의 줄 끝에서 끊기거나 붙임표가 빠진 것은 바른 주소로 잇고, 인용한 페이지가 없어진 것은 빈 글로 두어 글자로만 보인다. 보이는 글은 원문 그대로다.
const ECB = "https://www.ecb.europa.eu/stats/money/aggregates/anacredit/shared/pdf/";
const TAXUD = "https://taxation-customs.ec.europa.eu/";
const FIXED = [
  [`${ECB}List_of_national_iden tifiers.en.xlsx`, `${ECB}List_of_national_identifiers.en.xlsx`],
  [`${ECB}List_postal_code_formatting_ rules_and_regular_expressions.xlsx`, `${ECB}List_postal_code_formatting_rules_and_regular_expressions.xlsx`],
  [`${TAXUD}carbon-border-adjustmentmechanism/`, `${TAXUD}carbon-border-adjustment-mechanism/`],
  [`${TAXUD}customs-4/customs-procedures-import-and-export-0/what-importation/inward-processing_en`, ""],
  ["https://ec.europa.eu/eurostat/ramon/nomenclatures/index.cfm?TargetUrl=LST_NOM_DTL&StrNom= CN_2022", ""],
];

export function addresses(text) {
  const found = [];
  let rest = 0;
  for (const hit of text.matchAll(ADDRESS)) {
    if (hit.index < rest) continue;
    const plain = hit[0].replace(/[.,;:'’]+$/, "");
    const fixed = FIXED.find(([written]) => text.startsWith(written, hit.index));
    const end = hit.index + Math.max(plain.length, fixed ? fixed[0].length : 0);
    rest = end;
    if (!fixed) found.push([hit.index, end, plain]);
    else if (fixed[1]) found.push([hit.index, end, fixed[1] + plain.slice(fixed[0].length)]);
  }
  return found;
}
