"""품목명으로 찾는 규칙(site/js/cn/words.js): 표기 맞추기, 낱말 가르기, 얼마나 잘 맞는지, 맞는 이름이 없을 때 대신 찾을 말."""
import json
import pathlib
import shutil
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = r"""
import { isTrade, kept, nearest, plain, rank, shorter, wordsOf } from './site/js/cn/words.js';
const at = (text, name, trade = []) => rank(wordsOf(text), name, trade);
console.log(JSON.stringify({
  spelt: ['스테인레스 볼트', 'SUS304', 'STS 316L 파이프', '플렌지', '알미늄', '페로텅스텐', '스텐 식기', '페로망간'].map(plain),
  words: [wordsOf('열연 강판'), wordsOf('못 a ab'), wordsOf('알루미늄 6061 봉'), wordsOf('7318 15')],
  kept: [kept('경첩(자물쇠 제외)'), kept('관(정밀관·7304 51 10 제외, 용접한 것)'), kept('스테인리스강 외의 철강으로 만든 볼트'), kept('Fans (excl. table fans)')],
  ranks: {
    lead: at('볼트', '볼트와 너트'), within: at('너트', '볼트와 너트'), trade: at('와이어', '철이나 비합금강의 선', ['철선', '와이어']), tradeLead: at('와이어', '선재', ['와이어로드']),
    note: at('플랜지', 'I형강(플랜지의 면이 평행한 것)'), tradeWithin: at('볼트', '그 밖의 제품', ['알루미늄 볼트']), none: at('자전거', '볼트'), excluded: at('자물쇠', '경첩(자물쇠 제외)'), empty: at('', '볼트'),
  },
  alloy: [at('합금강', '철이나 비합금강의 선'), at('합금강', '그 밖의 합금강의 선'), at('비합금강', '철이나 비합금강의 선')],
  short: [at('hr', 'Three-phase motors'), at('hr', '강판', ['HR코일']), at('dri', '환원철', ['DRI'])],
  one: [at('박', '알루미늄의 박(두께 0.2 mm 이하)'), at('박', '기어박스'), at('관', '관과 중공 프로파일'), at('관', '강관')],
  joined: at('선반', '선', ['소둔선', '반생']),
  isTrade: [isTrade(wordsOf('열연 강판'), ['열연강판']), isTrade(wordsOf('강판'), ['열연강판'])],
  nearest: nearest(['볼트', '너트와 볼트', '못(볼트 포함)', '핀'], ['볼트'], (name) => ({ name })),
  shorter: [shorter('육각볼트', ['볼트', '트']), shorter('스테인리스 볼트', ['볼트']), shorter('브레이크 패드', ['브레이크']), shorter('무방향성전기강판', ['강판', '전기강판']), shorter('자전거', ['볼트']), shorter('볼트', ['볼트'])],
}));
"""


@unittest.skipUnless(shutil.which("node"), "node가 없음")
class WordsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], cwd=ROOT, capture_output=True, text=True)
        assert done.returncode == 0, done.stderr
        cls.out = json.loads(done.stdout)

    def test_spellings_are_brought_together(self):
        self.assertEqual(self.out["spelt"], ["스테인리스볼트", "스테인리스", "스테인리스파이프", "플랜지", "알루미늄", "페로텅스텐", "스테인리스식기", "페로망가니즈"])

    def test_words_leave_out_bare_numbers(self):
        self.assertEqual(self.out["words"], [["열연", "강판"], ["못", "ab"], ["알루미늄", "봉"], []])

    def test_what_a_name_excludes_is_not_matched(self):
        self.assertEqual(self.out["kept"], ["경첩()", "관(, 용접한 것)", " 철강으로 만든 볼트", "Fans "])
        self.assertEqual(self.out["ranks"]["excluded"], -1)

    def test_order_of_nearness(self):
        ranks = self.out["ranks"]
        self.assertEqual([ranks[key] for key in ("lead", "within", "trade", "tradeLead", "note", "tradeWithin", "none", "empty")], [0, 1, 2, 3, 4, 5, -1, -1])
        self.assertEqual(self.out["nearest"], ["볼트", "너트와 볼트", "못(볼트 포함)"])

    def test_words_that_only_look_alike_do_not_match(self):
        self.assertEqual([number >= 0 for number in self.out["alloy"]], [False, True, True])
        self.assertEqual([number >= 0 for number in self.out["short"]], [False, True, True])
        self.assertEqual([number >= 0 for number in self.out["one"]], [True, False, True, True])
        self.assertEqual(self.out["joined"], -1)   # 이웃한 두 말을 이은 글("소둔선반생")에서 찾지 않는다

    def test_exact_trade_words_and_the_word_to_try_instead(self):
        self.assertEqual(self.out["isTrade"], [True, False])
        self.assertEqual(self.out["shorter"], ["볼트", "볼트", "브레이크", "전기강판", "", ""])


if __name__ == "__main__":
    unittest.main()
