"""유럽의회 문서 번호의 차례와 어긋난 날짜."""
import unittest

from tools.archive import chronology
from tools.publish import add_items

ROWS = [
    {"procedure": "2025/0001(COD)", "date": "2026-10-22", "event": "Decision", "reference": "T10-0363/2026"},
    {"procedure": "2026/0211(COD)", "date": "2026-09-15", "event": "Decision", "reference": "T10-0420/2026", "seenOn": "2026-12-18"},
    {"procedure": "2025/0002(COD)", "date": "2026-09-10", "event": "Decision", "reference": "T10-0300/2026"},
]
ITEM = {"sourceCode": "ep-oeil-2026-0211", "title": "유럽의회 채택", "summary": "유럽의회가 2026년 9월 15일에 채택했습니다.", "published": "2026-09-15"}


class ChronologyTest(unittest.TestCase):
    def test_a_later_number_with_an_earlier_date_is_doubted(self):
        self.assertEqual(list(chronology.doubts(ROWS)), [1])

    def test_numbers_in_order_are_fine(self):
        self.assertEqual(chronology.doubts([ROWS[0], ROWS[2]]), {})

    def test_other_series_are_not_compared(self):
        self.assertEqual(chronology.doubts([ROWS[0], {**ROWS[1], "reference": "A10-0420/2026"}]), {})

    def test_first_seen_keeps_the_old_day_and_marks_new_events(self):
        old = [{**ROWS[0], "seenOn": "2026-10-23"}, dict(ROWS[2])]
        now = chronology.first_seen([dict(ROWS[0]), {k: v for k, v in ROWS[1].items() if k != "seenOn"}, dict(ROWS[2])], old, "2026-12-18")
        self.assertEqual([row.get("seenOn") for row in now], ["2026-10-23", "2026-12-18", None])

    def test_a_doubted_date_is_not_published_without_a_confirmation(self):
        self.assertEqual(len(add_items.doubted_dates(ITEM, {}, ROWS)), 1)
        self.assertEqual(add_items.doubted_dates(ITEM, {"factNote": "T10-0420/2026: 이사회 문서로 확인"}, ROWS), [])
        self.assertEqual(add_items.doubted_dates({**ITEM, "sourceCode": "ep-oeil-2025-0001"}, {}, ROWS), [])


class FactNoteTest(unittest.TestCase):
    def test_a_note_excuses_only_the_noted_value(self):
        item = {"title": "t", "summary": "약 12만 원과 77건"}
        found = add_items.fact_problems(item, {"factNote": "12는 환산 설명"}, "nothing here")
        self.assertEqual(len(found), 1)
        self.assertIn("77", found[0])
        self.assertNotIn("12만", found[0])

    def test_a_note_never_excuses_a_different_bound(self):
        found = add_items.fact_problems({"title": "t", "summary": "99% 이상"}, {"factNote": "경계가 다름 99% 이상은 표기 차이"}, "over 99%")
        self.assertEqual(len(found), 1)


if __name__ == "__main__":
    unittest.main()
