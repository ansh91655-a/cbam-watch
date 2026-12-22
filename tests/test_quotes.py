"""소식의 원문 발췌를 읽기 좋은 꼴(quote)로 바꾸는 도구의 시험."""
import json
import shutil
import subprocess
import unittest

from tools.common.jsonio import read_json
from tools.publish import quotes
from tools.publish.quotes import evidence, journal, oeil, prose, shape
from tools.publish.quotes.lines import date_of, split


def kinds(quote):
    return [part["kind"] for part in quote.get("parts", [])]


class Lines(unittest.TestCase):
    def test_a_line_that_is_only_a_date_is_read_in_every_notation(self):
        for text in ("30Sep2026", "7 April 2026", "Monday 7 December 2026", "15/10/2026", "31.7.2026", "2026-12-07"):
            self.assertIsNotNone(date_of(text), text)
        self.assertEqual(date_of("Monday 7 December 2026"), (2026, 12, 7))
        self.assertIsNone(date_of("On 7 April 2026"))


class Prose(unittest.TestCase):
    def read(self, text):
        return prose.read(split(text))

    def test_title_sentences_and_list_are_told_apart_and_the_date_line_is_dropped(self):
        found = self.read("A new factsheet\n14 January 2026\nThe Commission published it today.\nThe split is as follows:\nIron & Steel: 98%\nCement: 0,5%\nMore will follow later this year.")
        self.assertEqual(found["title"], "A new factsheet")
        self.assertEqual(kinds(found), ["p", "p", "li", "li", "p"])

    def test_a_list_joined_by_semicolons_goes_on_to_its_last_line(self):
        found = self.read("Title of the notice\nThe steps are:\nregister for access; and\nsubmit the application.\nThe portal opens today.")
        self.assertEqual(kinds(found), ["p", "li", "li", "p"])

    def test_a_sentence_that_points_to_a_link_keeps_its_text(self):
        found = self.read("Call for evidence\nYou can send feedback until 25 September 2025 here:")
        self.assertEqual(found["parts"], [{"kind": "p", "text": "You can send feedback until 25 September 2025 …"}])

    def test_a_question_at_the_top_is_the_title_and_a_bare_heading_at_the_end_is_dropped(self):
        found = self.read("Do you import any of these products?\nThe new factsheet is available in seven languages.\nGeneral publications")
        self.assertEqual(found["title"], "Do you import any of these products?")
        self.assertEqual(kinds(found), ["p"])


class Journal(unittest.TestCase):
    ROWS = split("""2026/1740
31.7.2026
COMMISSION IMPLEMENTING REGULATION (EU) 2026/1740
of 20 July 2026
correcting Implementing Regulation (EU) 2025/2621
Article 2
Entry into force
It shall apply from 1 January 2026.""")

    def test_name_dates_and_article_are_put_in_their_places(self):
        self.assertTrue(journal.fits(self.ROWS))
        found = journal.read(self.ROWS)
        self.assertEqual(found["title"], "Commission Implementing Regulation (EU) 2026/1740 of 20 July 2026 correcting Implementing Regulation (EU) 2025/2621")
        self.assertEqual(found["facts"], [["채택", "2026년 7월 20일"], ["관보 게재", "2026년 7월 31일(2026/1740)"]])
        self.assertEqual(found["parts"], [{"kind": "h", "text": "Article 2 Entry into force"}, {"kind": "p", "text": "It shall apply from 1 January 2026."}])


class Oeil(unittest.TestCase):
    def test_scattered_cells_become_a_table_in_date_order(self):
        found = oeil.read(split("""2026/0211(COD)
EU Emissions Trading System: heat and fuel benchmark values
Awaiting committee decision
07/12/2026 | Vote in committee, 1st reading | PE798.526
18/11/2026
Text agreed during interinstitutional negotiations
PE798.526"""))
        self.assertEqual(found["facts"], [["절차 번호", "2026/0211(COD)"], ["현재 단계", ["위원회 결정 대기", "Awaiting committee decision"]]])
        self.assertEqual([row[0] for row in found["table"]["rows"]], ["2026-11-18", "2026-12-07"])
        self.assertEqual(found["table"]["rows"][1], ["2026-12-07", ["제1독회 위원회 표결", "Vote in committee, 1st reading"], "PE798.526"])


class Evidence(unittest.TestCase):
    EXCERPT = "Czech Accreditation Institute (CAI)\nYes\nTotal\n24\nThis Agreement is made on 7 December 2026."

    def test_what_is_not_in_the_excerpt_is_found(self):
        good = {"title": "czech accreditation institute (CAI)", "facts": [["협정 체결", "2026년 12월 7일"]], "table": {"head": ["기구", "답"], "rows": [[["체코", "Czech Accreditation Institute (CAI)"], "Yes"]]}}
        self.assertEqual(evidence.problems(good, self.EXCERPT), [])
        bad = {"facts": [["협정 체결", "2026년 12월 8일"]], "table": {"head": ["기구", "답"], "rows": [["전체", "25"]]}, "note": "모두 31곳입니다."}
        self.assertEqual(evidence.problems(bad, self.EXCERPT), ["정보: 2026-12-8", "표: 25", "설명: 31"])

    def test_the_note_may_lean_on_the_summary(self):
        self.assertEqual(evidence.problems({"note": "문서 17242/26이 알린 날짜입니다."}, self.EXCERPT, "문서 17242/26에 따르면 채택되었습니다."), [])


class Shape(unittest.TestCase):
    def test_rows_of_uneven_length_and_unknown_keys_are_refused(self):
        self.assertEqual(shape.problems({"table": {"head": ["가", "나"], "rows": [["1", "2"]]}}), [])
        self.assertTrue(shape.problems({"table": {"head": ["가", "나"], "rows": [["1"]]}}))
        self.assertTrue(shape.problems({"text": "글"}))
        self.assertTrue(shape.problems({"parts": [{"kind": "x", "text": "글"}]}))


class Accepted(unittest.TestCase):
    ITEM = {"id": "a", "sourceCode": "ec-documents", "summary": "인정기구 24곳입니다."}
    TABLE = {"table": {"head": ["기구", "답"], "rows": [["Total", "24"]]}}

    def test_fragments_are_not_shown_without_a_table(self):
        self.assertEqual(quotes.accepted(self.ITEM, "Yes\nTotal\n24"), ({}, []))

    def test_a_table_written_in_the_draft_is_used_only_when_it_matches(self):
        shown, why = quotes.accepted({**self.ITEM, "quote": self.TABLE}, "Yes\nTotal\n24")
        self.assertEqual((shown["quote"], why), (self.TABLE, []))
        shown, why = quotes.accepted({**self.ITEM, "quote": self.TABLE}, "Yes\nTotal\n22")
        self.assertEqual(shown, {})
        self.assertTrue(why)

    def test_attach_hands_the_page_a_quote_in_place_of_the_raw_lines(self):
        rows = quotes.attach([{**self.ITEM, "excerpt": "The template is now available for all operators of installations."}, {"id": "b", "excerpt": "Yes\nNo"}])
        self.assertEqual([("excerpt" in row, "quote" in row) for row in rows], [(False, True), (False, False)])


class Published(unittest.TestCase):
    def test_every_excerpt_on_the_site_reads_as_sentences_or_a_table(self):
        self.assertEqual(quotes.problems(read_json("data/items.json", {"items": []})["items"]), [])


SCRIPT = r"""
import { quoteName } from './site/js/news/quote.js';
console.log(JSON.stringify([
  quoteName({ parts: [{ kind: 'p', text: 'A sentence.' }] }),
  quoteName({ table: { head: [], rows: [] } }),
  quoteName({ parts: [{ kind: 'li', text: '3.5.7 Export files' }] }),
]));
"""


@unittest.skipUnless(shutil.which("node"), "node가 없으면 화면 모듈은 시험하지 않는다")
class Drawing(unittest.TestCase):
    def test_a_table_without_sentences_is_not_called_an_excerpt(self):
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr[-1500:])
        self.assertEqual(json.loads(done.stdout), ["원문 발췌", "원문 정보", "원문 정보"])


if __name__ == "__main__":
    unittest.main()
