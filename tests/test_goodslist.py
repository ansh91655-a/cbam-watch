"""코드 아래의 품목 목록: 찾던 품목명과 여섯 자리 코드로 묶는 셈(site/js/cn/goodslist.js)과 그 주소(site/js/cn/find.js)."""
import json
import subprocess
import unittest

SCRIPT = """
import { blocks, folded } from "./site/js/cn/goodslist.js";
import { asked, codeHref, hrefFor } from "./site/js/cn/find.js";
const row = (code, ko, also) => ({ code, ko, text: "", also });
const heads = ["볼트", "너트", "스크루"];   // 업계에서 부르는 말은 네 자리 코드가 함께 쓴다(실제 자료와 같게)
const rows = [row("73181100", "코치 스크루", heads), row("73181210", "나무나사", heads), row("73181290", "나무나사", heads), row("73181639", "너트", heads), row("73181640", "블라인드 리벳 너트", heads), row("73182200", "와셔", heads)];
const names = (list) => list.map((one) => [one.word || one.code, one.lines.map((line) => line.code)]);
const many = Array.from({ length: 31 }, (_, at) => row(String(73180000 + at * 7), "품목"));
const cut = (count, limit) => { const { now, rest } = folded(blocks(many.slice(0, count)), limit); return [now.reduce((sum, one) => sum + one.lines.length, 0), rest, now[0].count]; };
console.log(JSON.stringify({
  plain: names(blocks(rows)), named: names(blocks(rows, "너트")), none: names(blocks(rows, "합판")).length, all: names(blocks(rows.slice(3, 5), "너트")),
  cut: cut(31, 12), few: cut(14, 12), open: cut(31, Infinity),
  href: [codeHref("7318", "너트"), codeHref("73181639", "너트"), codeHref("7318"), hrefFor("7318", "너트"), hrefFor("볼트"), hrefFor("7318 15")],
  asked: ["7318-%EB%84%88%ED%8A%B8", "731815", "%EB%B3%BC%ED%8A%B8", "", "7318-15"].map(asked),
}));
"""


class GoodsListTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], capture_output=True, text=True, timeout=60)
        if done.returncode:
            raise AssertionError(done.stderr)
        cls.out = json.loads(done.stdout)

    def test_lines_are_grouped_by_the_six_digit_code(self):
        self.assertEqual(self.out["plain"], [["731811", ["73181100"]], ["731812", ["73181210", "73181290"]], ["731816", ["73181639", "73181640"]], ["731822", ["73182200"]]])

    def test_goods_named_like_the_word_come_first_and_only_once(self):
        self.assertEqual(self.out["named"][0], ["너트", ["73181639", "73181640"]])
        self.assertEqual([name for name, _ in self.out["named"][1:]], ["731811", "731812", "731822"])
        self.assertEqual(self.out["none"], 4)                       # 이름이 맞는 품목이 없으면 떼지 않는다
        self.assertEqual(self.out["all"], [["731816", ["73181639", "73181640"]]])   # 모두 맞아도 떼지 않는다

    def test_a_long_list_is_folded_and_says_how_many_are_left(self):
        self.assertEqual(self.out["cut"][:2], [12, 19])
        self.assertEqual(self.out["few"][:2], [14, 0])              # 한두 줄만 남으면 접지 않는다
        self.assertEqual(self.out["open"][:2], [31, 0])

    def test_the_address_keeps_the_word_that_led_to_the_code(self):
        self.assertEqual(self.out["href"], ["#cn-7318-%EB%84%88%ED%8A%B8", "#cn-73181639", "#cn-7318", "#cn-7318-%EB%84%88%ED%8A%B8", "#cn-%EB%B3%BC%ED%8A%B8", "#cn-731815"])
        self.assertEqual(self.out["asked"], [{"text": "7318", "word": "너트"}, {"text": "7318 15", "word": ""}, {"text": "볼트", "word": ""}, {"text": "", "word": ""}, {"text": "7318 15", "word": ""}])


if __name__ == "__main__":
    unittest.main()
