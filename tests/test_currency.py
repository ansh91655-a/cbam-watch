"""규정 원문이 지금 적용되는 글인지 알리는 말(tools.laws.currency)과, 하위 법령의 통합본을 찾는 일(tools.archive.consolidated)."""
import json
import subprocess
import unittest

from tools.archive import consolidated
from tools.laws import currency
from tools.run import laws_health

RELATED = [
    {"celex": "32025R0486", "title": "Commission Implementing Regulation (EU) 2025/486 of 17 March 2025 laying down rules"},
    {"celex": "02025R0486-20251225", "title": "Consolidated text"},
    {"celex": "32025R2621", "title": "Commission Implementing Regulation (EU) 2025/2621 on default values"},
]


class ConsolidatedTest(unittest.TestCase):
    def test_the_newest_consolidated_text_is_the_one_to_read(self):
        rows = RELATED + [{"celex": "02025R0486-20270101"}, {"celex": "02024R3210-20260101"}]
        self.assertEqual(consolidated.code_of("32025R0486", RELATED), "02025R0486-20251225")
        self.assertEqual(consolidated.code_of("32025R0486", rows), "02025R0486-20270101")
        self.assertEqual(consolidated.code_of("32025R2621", rows), "32025R2621")   # 통합본이 없으면 관보에 실린 글

    def test_an_act_that_is_still_shown_in_an_older_text_is_reported(self):
        stored = [{"celex": "32025R0486", "code": "32025R0486"}, {"celex": "32025R2621", "code": "32025R2621"}]
        self.assertEqual(consolidated.behind(stored, RELATED), [("32025R0486", "32025R0486", "02025R0486-20251225")])
        self.assertEqual(consolidated.behind([{"celex": "32025R0486", "code": "02025R0486-20251225"}], RELATED), [])
        found = laws_health._consolidated_problems(stored, RELATED)
        self.assertEqual(len(found), 1)
        self.assertIn("02025R0486-20251225", found[0])

    def test_the_day_is_read_from_the_head_of_the_published_text(self):
        self.assertEqual(consolidated.published_on(["Official Journal", "18.3.2025", "L series"]), "2025-03-18")
        self.assertEqual(consolidated.published_on(["02025R0486 — EN — 25.12.2025"]), "")


class CurrencyTest(unittest.TestCase):
    ENTRIES = [
        {"celex": "32025R2549", "date": "2025-12-10", "title": "Commission Implementing Regulation (EU) 2025/2549 of 10 December 2025 amending Implementing\u00a0Regulation (EU)\u00a02025/486 as regards the status"},
        {"celex": "32026R1740", "date": "2026-07-20", "title": "Commission Implementing Regulation (EU) 2026/1740 of 20 July 2026 correcting Implementing Regulation (EU) 2025/2621 as regards Annexes I and IV thereto"},
        {"celex": "32025R2621", "date": "2025-12-16", "title": "Commission Implementing Regulation (EU) 2025/2621 as regards default values"},
        {"celex": "02025R0486-20251225", "date": "2025-12-25", "title": ""},
    ]

    def states(self):
        rows = currency.changes(self.ENTRIES)
        self.assertEqual([(row["target"], row["by"], row["verb"], row["annexes"]) for row in rows], [("2025/486", "2025/2549", "개정", []), ("2025/2621", "2026/1740", "정정", ["I", "IV"])])
        acts = {"base": {"celex": "32025R0486", "consolidated": "2025-12-25"}, "values": {"celex": "32025R2621"}, "fix": {"celex": "32026R1740"}, "plain": {"celex": "32025R2620"}}
        homes = {"2025/2621": {"id": "values", "name": "기본값 이행규정", "holds": frozenset()}}
        holds = {"base": frozenset(["2025/2549"])}
        return {name: currency.state(act, rows, holds.get(name, frozenset()), "2026-12-24", homes) for name, act in acts.items()}

    def test_each_act_says_whether_its_text_is_current(self):
        found = self.states()
        self.assertEqual({name: row["key"] for name, row in found.items()}, {"base": "consolidated", "values": "behind", "fix": "changer", "plain": "asis"})
        # 정정이 본문에 반영되지 않은 법령은, 어느 법령이 어느 부속서를 고쳤는지 알린다
        fix = [{"by": "이행규정 (EU) 2026/1740", "verb": "정정", "celex": "32026R1740"}]
        self.assertEqual(found["values"]["parts"], {"annex-i": fix, "annex-iv": fix})
        self.assertIn("부속서 I과 IV가 이행규정 (EU) 2026/1740(2026년 7월 20일)으로 정정되었으나, 아래 본문에는", found["values"]["text"])
        self.assertIn("2026년 7월 20일", found["values"]["text"])
        self.assertIn("2026년 12월 24일 기준", found["plain"]["text"])

    def test_each_change_that_is_not_in_the_text_gets_its_own_clause(self):
        later = {"celex": "32027R0100", "date": "2027-01-10", "title": "Commission Implementing Regulation (EU) 2027/100 of 10 January 2027 amending Implementing Regulation (EU) 2025/2621 as regards Annex II thereto"}
        found = currency.state({"celex": "32025R2621"}, currency.changes(self.ENTRIES + [later]))
        self.assertIn("부속서 I과 IV가 이행규정 (EU) 2026/1740(2026년 7월 20일)으로 정정되었고, 부속서 II가 이행규정 (EU) 2027/100(2027년 1월 10일)으로 개정되었으나", found["text"])
        self.assertEqual((found["parts"]["annex-i"][0]["celex"], found["parts"]["annex-ii"][0]["celex"], found["parts"]["annex-ii"][0]["verb"]), ("32026R1740", "32027R0100", "개정"))
        # 통합본을 싣고 있으면 어느 날의 통합본인지 적는다
        newer = {"celex": "32027R0500", "date": "2027-03-01", "title": "Commission Implementing Regulation (EU) 2027/500 amending Implementing Regulation (EU) 2025/486"}
        found = currency.state({"celex": "32025R0486", "consolidated": "2025-12-25"}, currency.changes(self.ENTRIES + [newer]), frozenset(["2025/2549"]))
        self.assertEqual(found["key"], "behind")
        self.assertIn("이 법령이 이행규정 (EU) 2027/500(2027년 3월 1일)으로 개정되었으나, 아래에 실은 2025년 12월 25일 기준 통합본에는", found["text"])

    def test_a_correction_missing_from_the_body_of_the_consolidated_text_is_told(self):
        found = self.states()["base"]
        self.assertIn("제22조(3)", found["text"])      # 통합본의 머리에는 적혀 있으나 본문에는 없는 정정(GAPS)

    def test_a_correction_of_one_language_version_is_found_too(self):
        title = "Commission Implementing Regulation (EU) 2024/2649 of 10 October 2024 correcting the Swedish language version of Implementing Regulation (EU) 2023/1773 laying down the rules"
        row = currency.changes([{"celex": "32024R2649", "date": "2024-10-10", "title": title}])[0]
        self.assertEqual((row["target"], row["verb"], row["only"], row["kind"]), ("2023/1773", "정정", "스웨덴어", "이행규정"))

    def test_corrigenda_after_the_consolidated_text_are_named_with_the_act_they_correct(self):
        entries = self.ENTRIES + [{"celex": "32025R2549R(01)", "date": "2026-03-02", "title": ""}, {"celex": "32025R0486R(02)", "date": "2026-05-04", "title": ""},
                                  {"celex": "32025R0486R(01)", "date": "2025-04-01", "title": ""}, {"celex": "32025R2621R(01)", "date": "2026-06-01", "title": ""}]
        found = currency.state({"celex": "32025R0486", "consolidated": "2025-12-25"}, currency.changes(entries), frozenset(["2025/2549"]), entries=entries)
        self.assertIn("통합본의 기준일 뒤에 이 법령의 정오표(2026년 5월 4일), 이행규정 (EU) 2025/2549의 정오표(2026년 3월 2일)가 관보에 게재되었습니다.", found["text"])
        self.assertNotIn("2025년 4월 1일", found["text"])
        self.assertIn("고친 내용은 EUR-Lex에서 확인해 주세요.", found["text"])        # 어느 언어본을 고쳤는지 모르는 정오표

    def test_corrigenda_that_spare_the_english_text_say_so(self):
        found = currency.state({"celex": "32023R0956", "consolidated": "2025-10-20"}, [], entries=[{"celex": "32023R0956R(05)", "date": "2026-11-27"}])
        self.assertIn("이 법령의 정오표(2026년 11월 27일)가 관보에 게재되었습니다. 에스토니아어본만 고친 것이므로 영문 본문에는 영향이 없습니다.", found["text"])
        texts = {celex: currency.state({"celex": celex}, [], checked="2027-01-04")["text"] for celex in ("32025R2547", "32025R2546", "32099R0001")}
        self.assertIn("정오표 2건(2026년 6월 3일, 2026년 9월 18일)이 게재되었으며, 독일어·네덜란드어본만 고친 것이므로 영문 본문에는 영향이 없습니다.", texts["32025R2547"])
        self.assertTrue(texts["32025R2546"].endswith("관보의 정오표도 2026년 12월 30일까지 게재되지 않았습니다."))
        self.assertTrue(texts["32099R0001"].endswith("관보의 정오표가 있는지는 확인하지 않았습니다."))

    def test_the_screen_links_each_annex_to_the_act_that_changed_it(self):
        state = {"key": "behind", "acts": ["32026R1740", "32027R0100"], "parts": {"annex-i": [{"by": "가", "verb": "정정", "celex": "32026R1740"}, {"by": "다", "verb": "개정", "celex": "32026R2865", "from": "2027-01-01"}], "annex-ii": [{"by": "나", "verb": "개정", "celex": ""}]}}
        script = "import('./site/js/views/law/state.js').then((m) => { const s = JSON.parse(process.argv[1]); console.log(JSON.stringify(['annex-i', 'annex-i-2', 'annex-ii', 'art-1'].map((part) => m.fixedBy(s, part)))); });"
        done = subprocess.run(["node", "-e", script, json.dumps(state)], capture_output=True, text=True, check=True)
        one, again, two, none = json.loads(done.stdout)
        self.assertEqual([(row["href"], row["verb"], row.get("from")) for row in one], [("#law-32026R1740.annex-i", "정정", None), ("#law-32026R2865.annex-i", "개정", "2027-01-01")])
        self.assertEqual((again, two[0]["href"], none), (one, "#laws", []))   # 바꿔 넣은 새 부속서(annex-i-2)에도 같은 알림을 단다

    def test_an_act_that_applies_later_says_from_when(self):
        amending = {"celex": "32026R2865", "date": "2026-12-21", "title": "Commission Implementing Regulation (EU) 2026/2865 of 21 December 2026 amending Implementing Regulation (EU) 2025/2621 as regards certain default values"}
        rows = currency.changes(self.ENTRIES + [amending])
        self.assertEqual((rows[-1]["annexes"], rows[-1]["applies"]), (["I", "II"], "2027-01-01"))   # 제목에 없으므로 받아 둔 조문에서 읽는다
        base = currency.state({"celex": "32025R2621"}, rows)
        self.assertIn("부속서 I과 II가 이행규정 (EU) 2026/2865(2026년 12월 21일, 2027년 1월 1일 적용)으로 개정되었으나", base["text"])
        self.assertEqual([row["celex"] for row in base["parts"]["annex-i"]], ["32026R1740", "32026R2865"])
        self.assertEqual(base["parts"]["annex-ii"][0]["from"], "2027-01-01")
        # 부속서 I을 바꿔 넣은 정정 규정에도, 그 부속서가 다시 개정되었음을 알린다
        fix = currency.state({"celex": "32026R1740"}, rows, homes={"2025/2621": {"id": "32025R2621", "name": "기본값 이행규정", "holds": frozenset()}})
        self.assertIn("부속서 I이 그 뒤 이행규정 (EU) 2026/2865", fix["text"])
        self.assertEqual((list(fix["parts"]), fix["acts"]), (["annex-i"], ["32025R2621", "32026R2865"]))

    def test_an_act_outside_the_record_is_left_without_a_word(self):
        self.assertIsNone(currency.state({"celex": "32026R1862"}, [], frozenset(), ""))   # 기록이 다루지 않는 법령은 개정이 없다고 말할 수 없다
        self.assertIsNone(currency.state({"celex": ""}, []))


if __name__ == "__main__":
    unittest.main()
