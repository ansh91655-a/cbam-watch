"""용어집에서 찾기(site/js/terms/find.js): 말과 분류로 거르기, 분류의 건수, 쓰인 곳을 찾을 말. node로 돌려 본다."""
import json
import pathlib
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = """
import { categories, find, searchWord } from './site/js/terms/find.js';
const terms = [
  { en: 'embedded emissions', abbr: '', ko: '내재배출량', alt: '내재 배출량', note: '제품을 만드는 동안 나온 배출량', category: '산정' },
  { en: 'CBAM declarant', abbr: '', ko: '신고인', alt: '', note: '내재배출량을 신고하는 자', category: '신고' },
  { en: 'Emissions Trading System', abbr: 'ETS', ko: '배출권거래제', alt: '', note: '', category: '산정' },
];
const names = (list) => list.map((one) => one.ko);
process.stdout.write(JSON.stringify({
  all: names(find(terms)), word: names(find(terms, '내재배출량')), both: names(find(terms, '내재배출량', '신고')), abbr: names(find(terms, 'ets')),
  every: names(find(terms, 'embedded 제품')), none: names(find(terms, '없는 말')), kinds: categories(terms), empty: [find(null), categories(null)],
  used: [searchWord({ ko: '대표 연도(기준 연도)', en: 'x' }), searchWord({ ko: '가'.repeat(30), en: 'EN ISO 14181 (standard) / other' }), searchWord({ ko: '', en: '' })],
}));
"""


class TermFindTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], cwd=ROOT, capture_output=True, text=True, timeout=60)
        if done.returncode:
            raise AssertionError(done.stderr)
        cls.got = json.loads(done.stdout)

    def test_words_and_category_narrow_the_list(self):
        self.assertEqual(self.got["all"], ["내재배출량", "신고인", "배출권거래제"])
        self.assertEqual(self.got["word"], ["내재배출량", "신고인"])      # 설명에 나온 말도 찾는다
        self.assertEqual(self.got["both"], ["신고인"])
        self.assertEqual(self.got["abbr"], ["배출권거래제"])
        self.assertEqual(self.got["every"], ["내재배출량"])              # 넣은 말이 모두 있어야 한다
        self.assertEqual(self.got["none"], [])

    def test_categories_keep_the_order_of_the_glossary(self):
        self.assertEqual(self.got["kinds"], [{"name": "산정", "size": 2}, {"name": "신고", "size": 1}])
        self.assertEqual(self.got["empty"], [[], []])

    def test_the_word_to_look_up_is_short_and_bare(self):
        self.assertEqual(self.got["used"], ["대표 연도", "EN ISO 14181", ""])


if __name__ == "__main__":
    unittest.main()
