"""의견 보내기: 보낼 글과 메일 링크(site/js/feedback/message.js), 방금 보던 화면의 기억(origin.js), 화면에 이은 곳."""
import json
import pathlib
import shutil
import subprocess
import unittest
from urllib.parse import parse_qs, urlsplit

SCRIPT = r"""
import { body, KINDS, kindOf, LIMITS, links, PASTE, plain, subject, SUBJECT_TAG } from './site/js/feedback/message.js';
import { note, origin, tells } from './site/js/feedback/origin.js';
const from = { name: '영국 CBAM', url: 'https://example.org/#rules-uk-cbam' };
const text = '시행일이 다릅니다. "2027년 1월 1일"이 맞습니다.\n근거: 제3조 & 부속서';
const long = '긴 의견입니다. '.repeat(400);
const trail = [];
const step = (...at) => { note(...at); trail.push(origin()); };
step('rules', '규제', '#rules-uk-cbam'); step('rules', '영국 CBAM', '#rules-uk-cbam'); step('feedback', '의견 보내기', '#feedback'); step('home', '', '#home'); step('feedback', '의견 보내기', '#feedback');
console.log(JSON.stringify({
  tag: SUBJECT_TAG, kinds: KINDS, first: kindOf('없는 값').code, idea: kindOf('idea').code, limits: LIMITS, paste: PASTE, text, long,
  subject: subject(kindOf('source')), plain: plain(kindOf('error'), text, from), bare: body('  짧은 글 ', null),
  short: links('a.b@example.org', kindOf('error'), text, from), far: links('a.b@example.org', kindOf('error'), long, from),
  trail, tells: ['home', 'news', 'item', 'search', 'missing', 'feedback'].filter(tells),
}));
"""


def query(href):
    return {key: values[0] for key, values in parse_qs(urlsplit(href).query, keep_blank_values=True).items()}


@unittest.skipUnless(shutil.which("node"), "node가 없으면 화면의 셈은 시험하지 않는다")
class MessageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], capture_output=True, text=True)
        if done.returncode:
            raise AssertionError(done.stderr[-1500:])
        cls.seen = json.loads(done.stdout)

    def test_each_kind_has_a_name_an_icon_and_a_hint(self):
        icons = pathlib.Path("site/js/ui/icons.js").read_text(encoding="utf-8")
        codes = [kind["code"] for kind in self.seen["kinds"]]
        self.assertEqual(len(codes), len(set(codes)))
        for kind in self.seen["kinds"]:
            self.assertTrue(kind["name"] and kind["about"] and kind["hint"], kind)
            self.assertIn(f' "{kind["icon"]}": ', icons)
        self.assertEqual((self.seen["first"], self.seen["idea"]), (codes[0], "idea"))        # 모르는 값이면 첫 종류

    def test_the_mail_carries_the_text_and_the_screen_it_is_about(self):
        mail, gmail = self.seen["short"]["mail"], self.seen["short"]["gmail"]
        self.assertFalse(mail["long"] or gmail["long"])
        self.assertTrue(mail["href"].startswith("mailto:a.b@example.org?"))
        wanted = f'{self.seen["text"]}\n\n관련 화면: 영국 CBAM\nhttps://example.org/#rules-uk-cbam'
        self.assertEqual(query(mail["href"]), {"subject": f'{self.seen["tag"]} 잘못된 내용', "body": wanted.replace("\n", "\r\n")})
        self.assertEqual(query(gmail["href"]), {"view": "cm", "fs": "1", "to": "a.b@example.org", "su": f'{self.seen["tag"]} 잘못된 내용', "body": wanted})
        self.assertEqual(self.seen["plain"], f'{self.seen["tag"]} 잘못된 내용\n\n{wanted}')
        self.assertEqual(self.seen["bare"], "짧은 글")                                       # 고른 화면이 없으면 의견만

    def test_a_text_too_long_for_a_link_is_left_to_the_clipboard(self):
        for way in ("mail", "gmail"):
            one = self.seen["far"][way]
            self.assertTrue(one["long"], way)
            self.assertLessEqual(len(one["href"]), self.seen["limits"][way])
            self.assertIn(self.seen["paste"], query(one["href"])["body"])
            self.assertIn("#rules-uk-cbam", query(one["href"])["body"])                    # 어느 화면의 이야기인지는 링크에도 남는다

    def test_the_last_screen_is_remembered_until_another_one_is_opened(self):
        seen = {"name": "영국 CBAM", "hash": "#rules-uk-cbam"}
        self.assertEqual(self.seen["trail"][1:], [seen, seen, None, None])                  # 의견 화면을 다시 그려도 남고, 첫 화면으로 가면 지운다
        self.assertEqual(self.seen["tells"], ["news", "item"])


class PlaceTest(unittest.TestCase):
    def test_the_page_reads_the_address_from_the_settings(self):
        maker = json.loads(pathlib.Path("site/site.config.json").read_text(encoding="utf-8"))["maker"]
        self.assertTrue(maker["user"] and maker["host"])
        address = f'{maker["user"]}@{maker["host"]}'
        for path in [*pathlib.Path("site/js").rglob("*.js"), pathlib.Path("site/index.html"), pathlib.Path("README.md")]:
            self.assertNotIn(address, path.read_text(encoding="utf-8"), path)              # 주소는 설정에만, 둘로 나눠 적는다

    def test_the_subject_tag_is_the_one_the_operator_searches_for(self):
        self.assertIn('SUBJECT_TAG = "[CBAM 규제동향 의견]"', pathlib.Path("site/js/feedback/message.js").read_text(encoding="utf-8"))
        self.assertIn("CBAM 규제동향 의견", pathlib.Path("README.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
