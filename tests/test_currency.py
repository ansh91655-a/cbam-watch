"""규정 원문이 지금 적용되는 글인지 알리는 말(tools.laws.currency)과, 하위 법령의 통합본을 찾는 일(tools.archive.consolidated)."""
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
        self.assertEqual(found["values"]["parts"], {"annex-i": "이행규정 (EU) 2026/1740", "annex-iv": "이행규정 (EU) 2026/1740"})
        self.assertIn("2026년 7월 20일", found["values"]["text"])
        self.assertIn("2026년 12월 24일 기준", found["plain"]["text"])

    def test_an_act_outside_the_record_is_left_without_a_word(self):
        self.assertIsNone(currency.state({"celex": "32026R1862"}, [], frozenset(), ""))   # 기록이 다루지 않는 법령은 개정이 없다고 말할 수 없다
        self.assertIsNone(currency.state({"celex": ""}, []))


if __name__ == "__main__":
    unittest.main()
