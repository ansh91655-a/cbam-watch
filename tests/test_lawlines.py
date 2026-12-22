"""규정 원문의 화면이 문단을 줄로 묶는 일(js/laws/lines.js)과 글을 조각으로 자르는 일(js/laws/pieces.js), 인용에서 번호와 문장 부호를 잇는 일(js/laws/cite.js)."""
import json
import shutil
import subprocess
import unittest

SCRIPT = r"""
import { citeBlock } from './site/js/laws/cite.js';
import { headingLevel, lines, sections } from './site/js/laws/lines.js';
import { pieces } from './site/js/laws/pieces.js';

const both = (texts) => texts.map((text) => [text, text]);
const amending = { id: 'art-1', kind: 'article', blocks: both(['Regulation (EU) 2023/956 is amended as follows:', '(1) paragraph 3 is replaced by the following:', '‘3. New.', '(a) goods.’;', '(2) Article 5 is deleted.']),
  shapes: ['p', 'li', 'li', 'li', 'li'], indents: [0, 1, 1, 2, 1], leads: ['', '(1)', '‘3.', '(a)', '(2)'], boxes: [[2, 3, 1]],
  entries: [{ at: 1, no: '(1)', name: '제2조 개정' }, { at: 4, no: '(2)', name: '제5조 삭제' }] };
const definitions = { id: 'annex-1', kind: 'annex', blocks: [['EmInst', 'EmInst'], ['is the emissions of the installation', '는 사업장의 배출량이다'], [';', ';'], ['(Equation 1)', '(식 1)'], ['Gas', '가스'], ['265', '265'], ['Alone', '강조']],
  shapes: ['lead', 'li', 'tail', 'formula', 'th:1:1:1', 'td:1:1:2', 'td:2:1:1'], indents: [1, 1, 1, 0, 0, 0, 0] };
const annex = { id: 'annex-2', kind: 'annex', blocks: [['1. DEFINITIONS (definitions)', '1. 정의(definitions)'], ['Text', '글'], ['2. METHODS', '2. 방법'], ['2.1. Scope', '2.1. 범위']], shapes: ['h1', 'p', 'h1', 'h2'] };
const act = { id: 'x', group: 'act', name: '이행규정', official: 'Regulation (EU) 2025/2547' };
const brief = (rows) => rows.map((row) => [row.type, row.at ?? [row.from, row.to], row.depth ?? null, row.lead ?? null, row.box, row.top]);
const cut = (text, more) => pieces(text, more).map((one) => (one.picture ? `[${one.picture[0]}]` : [one.text.replaceAll('\u00a0', ' ').replaceAll('\u2060', ''), ...one.names].join('|')));

console.log(JSON.stringify({
  amending: brief(lines(amending)),
  definitions: lines(definitions).map(({ type, at, from, to, terms, tails, alone }) => ({ type, at, from, to, terms, tails, alone })),
  plain: brief(lines({ id: 'p', kind: 'section', blocks: both(['One.', 'Two.']) })),
  unread: lines({ id: 'c', kind: 'closing', blocks: both(['(1)']), shapes: ['lead'] }).map(({ type, at }) => [type, at]),
  levels: ['h3', 'p', undefined].map(headingLevel),
  entries: sections(amending), heads: sections(annex), none: sections({ id: 'art-2', kind: 'article', blocks: [], shapes: ['h1', 'h1'] }),
  styled: cut('(a) CO2e 배출량(embedded emissions)과 (iii)호', { styles: [[6, 7, 'sub']], from: 4, glossed: true }),
  linked: cut('ELI: http://data.europa.eu/eli/reg/2023/956/oj).', {}),
  unlinked: cut('www., http://www. 또는 https://www.로 시작한다. 예: https://www.example.com, http://example.com/a', {}),
  josa: cut('https://ec.europa.eu/cbam에서 볼 수 있다', {}),
  fixed: ['(https://www.ecb.europa.eu/stats/money/aggregates/anacredit/shared/pdf/List_of_national_iden tifiers.en.xlsx 참조). 이어서',
    '참조: https://taxation-customs.ec.europa.eu/carbon-border-adjustmentmechanism/cbam-registry-and-reporting_en#o3ci.',
    '[14] 참조: https://taxation-customs.ec.europa.eu/customs-4/customs-procedures-import-and-export-0/what-importation/inward-processing_en'].map((text) => pieces(text, {}).filter((one) => one.href).map((one) => [one.text.replace(/\u00a0/g, ' '), one.href])),
  paired: cut('정의(https://ec.europa.eu/eurostat/index.php?title=Glossary:Combined_nomenclature_(CN))를 볼 것', {}),
  found: cut('내재배출량의 검증', { needles: ['검증'] }),
  drawn: cut('는 질량이다', { pictures: [[0, '001.jpg', 20, 18]] }),
  unit: cut('전기(kg N/t)와 사업자(operator)', { glossed: true }),
  cited: citeBlock(act, definitions, 1, 'https://example.org/', lines(definitions)[0]).split('\n').slice(0, 2),
}));
"""


@unittest.skipUnless(shutil.which("node"), "node가 없음")
class LawLines(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], capture_output=True, text=True, timeout=60)
        if done.returncode:
            raise AssertionError(done.stderr[-2000:])
        cls.found = json.loads(done.stdout)

    def test_new_text_of_an_amendment_is_one_box(self):
        rows = self.found["amending"]
        self.assertEqual([row[4] for row in rows], [None, None, {"depth": 1, "first": True, "last": False}, {"depth": 1, "first": False, "last": True}, None])

    def test_line_is_drawn_only_above_the_outermost_numbers(self):
        self.assertEqual([row[5] for row in self.found["amending"]], [False, True, False, False, True])

    def test_names_formulas_and_tables(self):
        first, second, third, fourth = self.found["definitions"]
        self.assertEqual((first["type"], first["at"], first["terms"], first["tails"]), ("row", 1, [0], [2]))
        self.assertEqual((second["type"], second["at"]), ("equation", 3))
        self.assertEqual((third["type"], third["from"], third["to"], third["alone"]), ("table", 4, 5, False))
        self.assertTrue(fourth["alone"])

    def test_documents_without_shapes_stay_paragraphs(self):
        self.assertEqual(self.found["plain"], [["row", 0, 0, "", None, False], ["row", 1, 0, "", None, False]])
        self.assertEqual(self.found["unread"], [["row", 0]])      # 뒤에 글이 없는 번호도 빠지지 않는다

    def test_contents(self):
        self.assertEqual(self.found["levels"], [3, 0, 0])
        self.assertEqual(self.found["entries"], [{"at": 1, "text": "(1) 제2조 개정", "level": 1}, {"at": 4, "text": "(2) 제5조 삭제", "level": 1}])
        self.assertEqual(self.found["heads"], [{"at": 0, "level": 1, "text": "1. 정의"}, {"at": 2, "level": 1, "text": "2. 방법"}, {"at": 3, "level": 2, "text": "2.1. 범위"}])
        self.assertEqual(self.found["none"], [])

    def test_text_is_cut_by_its_marks(self):
        self.assertEqual(self.found["styled"], ["CO", "2|sub", "e 배출량", "(embedded emissions)|gloss", "과 (iii)호"])
        self.assertEqual(self.found["unit"], ["전기(kg N/t)와 사업자", "(operator)|gloss"])
        self.assertEqual(self.found["linked"], ["ELI: ", "http://data.europa.eu/eli/reg/2023/956/oj|link", ")."])
        self.assertEqual([one for one in self.found["unlinked"] if one.endswith("|link")], [])                  # 도메인이 없는 토막과 예시 주소
        self.assertEqual(self.found["josa"], ["https://ec.europa.eu/cbam|link", "에서 볼 수 있다"])
        self.assertEqual(self.found["paired"], ["정의(", "https://ec.europa.eu/eurostat/index.php?title=Glossary:Combined_nomenclature_(CN)|link", ")를 볼 것"])
        self.assertEqual(self.found["found"], ["내재배출량의 ", "검증|hit"])
        self.assertEqual(self.found["drawn"], ["[001.jpg]", "는 질량이다"])

    def test_torn_addresses_lead_to_the_right_page(self):
        """원문 PDF에서 끊긴 주소는 글자는 그대로 두고 바른 주소로 잇는다. 없어진 페이지는 잇지 않는다."""
        ecb = "https://www.ecb.europa.eu/stats/money/aggregates/anacredit/shared/pdf/"
        taxud = "https://taxation-customs.ec.europa.eu/"
        self.assertEqual(self.found["fixed"], [
            [[f"{ecb}List_of_national_iden tifiers.en.xlsx", f"{ecb}List_of_national_identifiers.en.xlsx"]],
            [[f"{taxud}carbon-border-adjustmentmechanism/cbam-registry-and-reporting_en#o3ci", f"{taxud}carbon-border-adjustment-mechanism/cbam-registry-and-reporting_en#o3ci"]],
            [],
        ])

    def test_citation_reads_as_one_sentence(self):
        self.assertEqual(self.found["cited"], ["[원문] EmInst is the emissions of the installation;", "[국문] EmInst 는 사업장의 배출량이다;"])


if __name__ == "__main__":
    unittest.main()
