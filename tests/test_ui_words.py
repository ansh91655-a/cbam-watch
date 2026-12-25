"""화면 말투: 쓰지 않기로 한 말이 화면의 글에 다시 들어오지 않는지(tools/check/ui_words.py, sources/ui-words.json)."""
import pathlib
import re
import tempfile
import unittest

from tools.check import ui_words
from tools.common.jsonio import read_json, write_json

WORDS = [{"avoid": "어림", "use": "추정"}, {"avoid": "차례(?!로)", "use": "순서"}]


class ReadTest(unittest.TestCase):
    def test_only_the_text_between_quotes_is_read(self):
        code = "// 어림한 값을 적는다\nconst a = h(\"p\", { text: \"추정 비용\" }); // 어림\n/* 어림\n   여러 줄 */\nconst b = `${count(n)}개 항목`;\nconst c = \"plain\";\n"
        self.assertEqual(ui_words.script_texts(code), [(2, "추정 비용"), (5, "${count(n)}개 항목")])

    def test_a_text_inside_another_is_read_too(self):
        code = "const a = `처음 글.${x ? ` ${day} 갱신본` : \"\"}`;\n"
        self.assertIn("갱신본", " ".join(text for _, text in ui_words.script_texts(code)))

    def test_an_address_in_a_string_is_not_taken_for_a_comment(self):
        self.assertEqual(ui_words.script_texts('const a = ["https://example.eu/a", "원문 보기"];'), [(1, "원문 보기")])

    def test_the_words_used_to_find_a_screen_are_left_out(self):
        self.assertEqual(ui_words.script_texts('docs: { name: "문서 자료실", words: ["원문 대장", "자료실"] },'), [(1, "문서 자료실")])

    def test_a_page_is_read_without_its_comments_styles_and_scripts(self):
        page = "<!-- 어림 -->\n<style>/* 어림 */</style>\n<p>추정</p>\n<script>\n// 어림\n</script>\n<h1>안내</h1>"
        self.assertEqual(ui_words.page_texts(page), [(3, "<p>추정</p>"), (7, "<h1>안내</h1>")])


class FindTest(unittest.TestCase):
    def test_a_word_is_reported_with_what_to_write_instead(self):
        self.assertEqual(ui_words.find("어림한 비용", WORDS), [("어림", "추정")])
        self.assertEqual(ui_words.find("차례로 설명합니다", WORDS), [])

    def test_problems_name_the_place_in_scripts_pages_and_data(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            (root / "site" / "js").mkdir(parents=True)
            (root / "site" / "js" / "a.js").write_text('const a = 1;\nconst b = "어림한 비용";\n', encoding="utf-8")
            (root / "site" / "index.html").write_text("<p>\n차례\n</p>", encoding="utf-8")
            (root / "data").mkdir()
            write_json(root / "data" / "prepare.json", {"lead": "차례로 봅니다", "roles": [{"groups": [{"name": "어림", "items": [{"title": "값의 차례"}]}]}]})
            found = [(where, avoid) for where, avoid, _, _ in ui_words.problems(root, WORDS)]
        self.assertEqual(found, [("site/js/a.js:2", "어림"), ("site/index.html:2", "차례"), ("data/prepare.json roles.0.groups.0.name", "어림"),
                                 ("data/prepare.json roles.0.groups.0.items.0.title", "차례")])


class RepositoryTest(unittest.TestCase):
    def test_the_list_is_written_with_working_patterns(self):
        words = read_json(ui_words.SOURCE, {})["words"]
        self.assertGreaterEqual(len(words), 20)
        self.assertEqual(len(words), len({word["avoid"] for word in words}))
        for word in words:
            self.assertTrue(re.compile(word["avoid"]) and word["use"].strip(), word)

    def test_every_place_in_the_data_is_still_there(self):
        for name, places in ui_words.TEXTS.items():
            body = read_json(name, None)
            for place in places:
                self.assertTrue(ui_words._reach(body, place.split(".")), f"{name} {place}")

    def test_the_site_speaks_in_one_voice(self):
        found = [f"{where}: '{avoid}' 대신 '{use}' ({text[:60]})" for where, avoid, use, text in ui_words.problems()]
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
