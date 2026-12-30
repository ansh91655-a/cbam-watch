"""품목명의 국문 참고 번역(data/cn-ko.json, tools/cn/korean.py)과 품목명으로 찾기(site/js/cn/find.js, 비용 추정과 부문별 표의 찾기, 사이트 검색)."""
import json
import pathlib
import shutil
import subprocess
import unittest

from tools.cn import korean
from tools.common.jsonio import read_json

ROOT = pathlib.Path(__file__).resolve().parent.parent
CN = {"current": [{"shown": "7318", "codes": ["7318"], "text": "Screws, bolts, nuts", "sector": "iron_steel", "gases": ["CO2"]},
                  {"shown": "72", "codes": ["72"], "text": "Iron and steel", "sector": "iron_steel", "gases": ["CO2"], "except": [{"shown": "7204", "codes": ["7204"], "text": "Ferrous waste"}]}],
      "proposed": [{"shown": "8302 41 50", "codes": ["83024150"], "text": "Base metal mountings, of a width of <= 1.250 mm", "sector": "combined", "gases": ["CO2"]}], "dropped": []}
BOOK = {"annex": {"7318": "철강으로 만든 스크루·볼트·너트", "72": "철강", "7204": "철의 웨이스트와 스크랩", "8302 41 50": "창에 쓰는 부착구(폭 1,250 mm 이하)"},
        "goods": {"72085191": "평판압연제품(폭 2,050 mm 이상, 두께 4.75 mm 초과)"},
        "heads": [{"code": "7318", "name": "스크루·볼트·너트·리벳·와셔 등", "words": ["볼트", "너트", "직결피스"]}, {"code": "7204", "name": "철강 스크랩", "words": ["고철"]},
                  {"code": "7208", "name": "열연강판", "words": ["열연강판", "열연코일", "후판"]}, {"code": "8302", "name": "건축용 철물", "words": ["경첩", "도어클로저"]}]}
GOODS = [{"code": "72085191", "text": "Flat-rolled products, of a width of ≥ 2.050 mm, of a thickness of > 4,75 mm"}]
SCRIPT = r"""
import fs from 'node:fs';
import { asksByName, findGoods, hrefFor, instead, standing } from './site/js/cn/find.js';
import { search, unpack } from './site/js/calc/tables.js';
import { filterRows } from './site/js/sector/values.js';
import { codeRows } from './site/js/search/rows.js';
import { unpack as ukUnpack } from './site/js/ukcalc/compute.js';
const { cn, body, uk } = JSON.parse(fs.readFileSync(0, 'utf8'));
const book = unpack(body), short = (rows) => rows.map((row) => row.shown), codes = (rows) => rows.map((row) => row.code);
console.log(JSON.stringify({
  asks: ['볼트', '7318', '7318 15 볼트', 'bolt', '못', 'a', '', '731', 'H형강', 'CN 7318', '알루미늄 6061 봉', 'SUS304', '볼트 73181535', 'HS코드 7318'].map(asksByName), hrefs: ['볼트 ', '7318 15', ''].map((one) => hrefFor(one)),
  excluded: findGoods('스크랩', { ...cn, heads: [] }).map((row) => [row.shown, row.state]), instead: [instead('육각볼트', cn), instead('자전거', cn)],
  bolt: findGoods('볼트', cn).map((row) => [row.shown, row.ko, row.state, row.later, row.head]),
  scrap: findGoods('고철', cn).map((row) => [row.shown, row.state, row.later]),
  hinge: findGoods('경첩', cn).map((row) => [row.shown, row.later]),
  english: short(findGoods('bolts', cn)), none: findGoods('자전거', cn), blank: findGoods(' ', cn),
  spaced: short(findGoods('열연 강판', cn)),
  stand: [standing('7318', cn), standing('8302', cn)],
  calc: [codes(search(book.goods, '평판 압연')), codes(search(book.goods, '열연강판')), codes(search(book.goods, 'flat-rolled')), codes(search(book.goods, '7208')), codes(search(book.goods, '시멘트'))],
  uk: codes(search(ukUnpack ? ukUnpack(uk).goods : [], '열연강판')),
  good: { ko: book.goods[0].ko, also: book.goods[0].also },
  sector: [filterRows([{ code: '72085191', shown: '72085191', text: 'Flat', ko: '평판압연제품', also: ['열연강판', '후판'], rowText: '', routeName: '' }], '후판').length, filterRows([{ code: '72085191', shown: '72085191', text: 'Flat', ko: '평판압연제품', also: [], rowText: '', routeName: '' }], '후판').length],
  rows: codeRows(cn).map((row) => [row.ref.shown, row.form, row.names]),
}));
"""


class CheckTest(unittest.TestCase):
    def test_a_good_book_has_no_problem(self):
        self.assertEqual(korean.problems(BOOK, CN, GOODS), [])

    def test_a_number_that_is_not_in_the_english_is_reported(self):
        book = {**BOOK, "goods": {"72085191": "평판압연제품(폭 2,500 mm 이상, 두께 4.75 mm 초과)"}}
        found = korean.problems(book, CN, GOODS)
        self.assertEqual([where for where, _ in found], ["품목 72085191"])
        self.assertIn("원문에 없는 수: 2500.0", found[0][1])
        self.assertEqual(korean.blocking(found), found)

    def test_numbers_are_read_in_both_ways_of_writing(self):
        for text, number in (("406,4 mm", "406.4"), ("2.050 mm", "2050.0"), ("1 500 W", "1500.0"), ("1.000 l", "1000.0"), ("ten persons", "10.0")):
            self.assertIn(number, korean._numbers(text), text)

    def test_codes_in_a_name_are_not_numbers(self):
        self.assertEqual(korean.written("관(정밀관·7304 51 10 제외)"), set())
        self.assertEqual(korean.written("엔진(1,500 cm³ 이하, 8407 34 10의 엔진 제외)"), {"1500.0"})
        self.assertEqual(korean.written("세탁기(1회 세탁능력이 10 kg 이하)"), {"10.0"})

    def test_a_missing_name_is_told_but_does_not_stop_the_build(self):
        book = {**BOOK, "goods": {}, "heads": BOOK["heads"][:2]}
        found = korean.problems(book, CN, GOODS)
        self.assertEqual({what for _, what in found}, {korean.MISSING})
        self.assertEqual(korean.blocking(found), [])

    def test_a_code_without_words_in_the_law_needs_no_name(self):
        cn = {**CN, "current": [*CN["current"], {"shown": "8704 21 39", "codes": ["87042139"], "text": "", "sector": "x", "gases": []}]}
        self.assertEqual([where for where, _ in korean.problems(BOOK, cn, GOODS)], ["4자리 코드 8704"])

    def test_names_are_nouns_with_the_same_marks(self):
        book = {**BOOK, "goods": {"72085191": "평판압연제품을 말한다"}, "annex": {**BOOK["annex"], "7318": "스크루ㆍ볼트"}}
        self.assertEqual(len(korean.blocking(korean.problems(book, CN, GOODS))), 2)

    def test_a_remark_explains_a_number_that_differs_from_the_table(self):
        book = {**BOOK, "goods": {"72085191": "평판압연제품(폭 2,050 mm 이상, 두께 4.75 mm 이상 10 mm 이하)"}}
        self.assertEqual(len(korean.problems(book, CN, GOODS)), 1)
        self.assertEqual(korean.problems({**book, "remarks": {"72085191": "품목분류표의 두께는 10 mm 이하입니다."}}, CN, GOODS), [])
        self.assertEqual(len(korean.blocking(korean.problems({**BOOK, "remarks": {"99999999": "없는 품목"}}, CN, GOODS))), 1)

    def test_an_unreadable_book_stops_the_build(self):
        self.assertTrue(korean.blocking(korean.problems({}, CN, GOODS)))

    def test_the_real_book(self):
        """목록이 바뀌어 이름이 빠진 품목은 짓기를 멈추지 않지만, 틀린 이름은 있어서는 안 된다."""
        found = korean.problems(korean.load(), read_json(ROOT / "data/cn.json", {}), read_json(ROOT / "data/calc-goods.json", {})["goods"])
        self.assertEqual(korean.blocking(found), [])


class PublishTest(unittest.TestCase):
    def test_every_line_of_the_list_gets_its_name(self):
        cn = korean.with_names(CN, BOOK)
        self.assertEqual(cn["current"][0]["ko"], "철강으로 만든 스크루·볼트·너트")
        self.assertEqual(cn["current"][1]["except"][0]["ko"], "철의 웨이스트와 스크랩")
        self.assertEqual(cn["proposed"][0]["ko"], "창에 쓰는 부착구(폭 1,250 mm 이하)")
        self.assertEqual([head["code"] for head in cn["heads"]], ["7318", "7204", "7208", "8302"])
        self.assertNotIn("ko", CN["current"][0])   # 받은 자료를 고치지 않는다

    def test_goods_of_the_calculators_carry_the_name_at_the_end(self):
        body = korean.for_goods({"goods": [["72085191", "Flat", "iron_steel", 1.0], ["99999999", "Other", "iron_steel", 1.0]]}, BOOK, 5)
        self.assertEqual(body["goods"][0], ["72085191", "Flat", "iron_steel", 1.0, "", BOOK["goods"]["72085191"]])
        self.assertEqual(body["goods"][1][-1], "")
        self.assertEqual(body["heads"], [["7208", "열연강판", "열연강판", "열연코일", "후판"]])
        told = {**BOOK, "remarks": {"72085191": "표의 영문과 다름"}}
        row = {"goods": [["72085191", "Flat", "iron_steel", 1.0]]}
        self.assertEqual(korean.for_goods(row, told, 5)["remarks"], {"72085191": "표의 영문과 다름"})
        self.assertNotIn("remarks", korean.for_goods(row, told, 5, remarks=False))   # 영국의 표에는 해당하지 않는다


@unittest.skipUnless(shutil.which("node"), "node가 없음")
class FindTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        body = korean.for_goods({"goods": [["72085191", "Flat-rolled products", "iron_steel", [], [], []]], "rows": []}, BOOK, 6)
        uk = korean.for_goods({"goods": [["72085191", "Flat-rolled products", "iron_steel", 1.0]]}, BOOK, 5)
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], cwd=ROOT, capture_output=True, text=True, input=json.dumps({"cn": korean.with_names(CN, BOOK), "body": body, "uk": uk}))
        assert done.returncode == 0, done.stderr
        cls.out = json.loads(done.stdout)

    def test_names_and_codes_are_told_apart(self):
        self.assertEqual(self.out["asks"], [True, False, False, True, True, False, False, False, True, False, True, True, False, False])
        self.assertEqual(self.out["hrefs"], ["#cn-%EB%B3%BC%ED%8A%B8", "#cn-731815", "#cn-"])   # 첫 화면의 조회 칸도 이 주소로 보낸다

    def test_a_name_finds_the_heading_and_the_line_with_their_standing(self):
        self.assertEqual([row[0] for row in self.out["bolt"]], ["7318"])
        self.assertEqual(self.out["bolt"][0][2:4], ["in", False])
        self.assertEqual(self.out["scrap"], [["7204", "excluded", False]])
        self.assertEqual(self.out["hinge"], [["8302", True]])
        self.assertEqual(self.out["english"], ["7318"])
        self.assertEqual(self.out["spaced"], ["7208"])
        self.assertEqual(self.out["excluded"], [["7204", "excluded"]])   # 대상에서 제외한 품목도 그 코드로 찾는다
        self.assertEqual(self.out["instead"], ["볼트", ""])
        self.assertEqual([self.out["none"], self.out["blank"]], [[], []])
        self.assertEqual([self.out["stand"][0]["later"], self.out["stand"][1]["later"]], [False, True])

    def test_the_calculators_and_the_sector_table_find_by_korean_names(self):
        self.assertEqual(self.out["calc"], [["72085191"]] * 4 + [[]])
        self.assertEqual(self.out["uk"], ["72085191"])
        self.assertEqual(self.out["good"]["ko"], BOOK["goods"]["72085191"])
        self.assertIn("열연코일", self.out["good"]["also"])
        self.assertEqual(self.out["sector"], [1, 0])

    def test_the_site_search_reads_the_names_and_the_trade_words(self):
        rows = {shown: (form, names) for shown, form, names in self.out["rows"]}
        self.assertEqual(rows["7318"][0], "current")
        self.assertIn("직결피스", rows["7318"][1])
        self.assertEqual(rows["7208"][0], "head")
        self.assertIn("열연코일", rows["7208"][1])


if __name__ == "__main__":
    unittest.main()
