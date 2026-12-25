"""비용 추정의 원화 환산(site/js/calc/money.js)과 요약본 인쇄(site/js/views/calc/paper.js, site/css/calc-paper.css).
셈은 node로 돌려 보고, 화면은 글로 본다. 단추를 눌러 한 장이 지어지는지는 화면 점검(tools/sitecheck/checks/calc.mjs)이 본다."""
import json
import pathlib
import shutil
import subprocess
import unittest

from tools.publish import calc, ukcalc

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = r"""
import { crossRate, inWon, quarterText, rateText } from './site/js/calc/money.js';
const rows = [{ average: '2026-Q3', won: 1700, euro: 1.2 }, { average: '2026-Q4', won: 1790.0063, euro: 1.1866 }, { average: '2027-Q1', won: 0, euro: 1.2 }];
console.log(JSON.stringify({
  near: crossRate(rows), none: [crossRate([]), crossRate(undefined)],
  won: [inWon(1000, 1500), inWon(1000, ''), inWon(0, 1500), inWon(98196, 1508.52), inWon(1000, 'abc'), inWon(1000, -3)],
  words: [quarterText('2026-Q4'), rateText(1500), rateText(1508.52)],
}));
"""


def text(path):
    return (ROOT / path).read_text(encoding="utf-8")


@unittest.skipUnless(shutil.which("node"), "node가 없음")
class MoneyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], cwd=ROOT, capture_output=True, text=True, check=True)
        cls.out = json.loads(done.stdout)

    def test_cross_rate_uses_the_latest_usable_quarter(self):
        self.assertEqual(self.out["near"], {"value": 1508.52, "won": 1790.0063, "euro": 1.1866, "average": "2026년 4분기"})
        self.assertEqual(self.out["none"], [None, None])

    def test_won_needs_a_rate(self):
        won = self.out["won"]
        self.assertEqual(won[0], "약 150만 원")
        self.assertEqual([won[1], won[2], won[4], won[5]], ["", "", "", ""])
        self.assertEqual(won[3], "약 1억 4,813만 원")

    def test_words(self):
        self.assertEqual(self.out["words"], ["2026년 4분기", "1유로당 1,500원", "1유로당 1,508.52원"])


class PaperTest(unittest.TestCase):
    def test_latest_exchange_is_published_with_the_calculator(self):
        terms, goods, values = (json.loads(text(path)) for path in (calc.SOURCE, calc.GOODS, ukcalc.VALUES))
        body = calc.public(terms, goods, values["exchange"])
        last = values["exchange"][-1]
        self.assertEqual(body["exchange"], [{"average": last["average"], "won": last["won"], "euro": last["euro"]}])
        self.assertEqual(calc.public(terms, goods)["exchange"], [])

    def test_only_the_sheet_is_printed(self):
        css = text("site/css/calc-paper.css")
        self.assertIn(".calc-paper { display: none; }", css)
        self.assertIn("html[data-paper] main > :not(.calc-paper) { display: none !important; }", css)
        self.assertIn("css/calc-paper.css", text("site/index.html"))

    def test_sheet_says_what_it_is_based_on(self):
        code = text("site/js/views/calc/paper.js")
        for words in ("유의 사항과 근거", "자료 기준일", "50톤", "입력한 환율", "작성일"):
            self.assertIn(words, code)
        self.assertIn('text("fee")', code)      # 판매 수수료가 빠져 있다는 설명은 자료의 글을 그대로 쓴다
        self.assertIn("fee", {note["key"] for note in json.loads(text(calc.SOURCE))["notes"]})

    def test_rate_is_kept_with_the_other_values(self):
        code = text("site/js/views/calc/memory.js")
        self.assertIn("won: state.won", code)
        self.assertIn("won: number(saved.won)", code)


if __name__ == "__main__":
    unittest.main()
