"""규제가 가리키는 EU 법령의 날짜를 원문에서 읽는 일(tools.publish.rule_dates)."""
import unittest

from tools.publish import rule_dates

ACT = """L series
2025/2548
22.12.2025
COMMISSION IMPLEMENTING REGULATION (EU) 2025/2548
of 10 December 2025
laying down rules
This Regulation shall enter into force on the third day following that of its publication in the Official Journal of the European Union.
{applies}
Done at Brussels, 10 December 2025."""


class ReadTest(unittest.TestCase):
    def test_the_days_come_from_the_text_itself(self):
        self.assertEqual(rule_dates.read(ACT.format(applies="It shall apply from 1 January 2026.")),
                         {"adopted": "2025-12-10", "published": "2025-12-22", "force": "2025-12-25", "applies": "2026-01-01"})
        self.assertEqual(rule_dates.read(ACT.format(applies="2. It shall apply from 28 March 2025."))["applies"], "2025-03-28")

    def test_an_act_without_a_day_of_application_leaves_it_empty(self):
        self.assertEqual(rule_dates.read(ACT.format(applies=""))["applies"], "")   # 화면은 발효한 날을 적는다
        self.assertEqual(rule_dates.read("아무 날짜도 없는 글"), {"adopted": "", "published": "", "force": "", "applies": ""})

    def test_the_wait_until_entry_into_force_follows_the_text(self):
        text = ACT.format(applies="")
        self.assertEqual(rule_dates.read(text.replace("on the third day", "on the day"))["force"], "2025-12-23")
        self.assertEqual(rule_dates.read(text.replace("on the third day", "on the twentieth day"))["force"], "2026-01-11")
        self.assertEqual(rule_dates.read(text.replace("on the third day", "on the fifth day"))["force"], "")   # 모르는 말이면 지어내지 않는다

    def test_articles_that_apply_later_are_listed_once_in_order(self):
        text = "It shall apply from 1 October 2023. However:\n►M1 Articles 2a, 4 and 31 shall apply from 1 January 2026; ◄\nArticles 5 and 10 shall apply from 31 December 2024;\nArticle 9 shall apply from 1 January 2026."
        self.assertEqual(rule_dates.later(text, "2023-10-01"), ["2024-12-31", "2026-01-01"])
        self.assertEqual(rule_dates.later(text, ""), [])


class StoredTest(unittest.TestCase):
    """받아 둔 원문으로 읽은 값: 관보에 실린 날짜와 맞는지."""

    def test_the_basic_act_shows_every_day_its_articles_begin_to_apply(self):
        dates = rule_dates.of({"official": "Regulation (EU) 2023/956 · 2021/0214(COD)"})
        self.assertEqual((dates["adopted"], dates["published"], dates["applies"]), ("2023-05-10", "2023-05-16", "2023-10-01"))
        self.assertEqual(dates["later"][:2], ["2024-12-31", "2026-01-01"])
        self.assertIn({"by": "2025/2083", "verb": "개정", "only": "", "published": "2025-10-17"}, dates["after"])

    def test_corrigenda_are_counted_for_the_act_itself_only(self):
        entries = [{"celex": "32023R0956R(05)", "date": "2026-11-27"}, {"celex": "32023R0956R(04)", "date": "2025-09-19"}, {"celex": "32025R2083R(01)", "date": "2025-11-12"}, {"celex": "32023R0956", "date": "2023-05-10"}]
        found = rule_dates.corrected("32023R0956", entries)
        self.assertEqual(found["corrigenda"], ["2023-06-29", "2023-09-21", "2024-03-06", "2025-09-19", "2026-11-27"])   # 기록과 손으로 확인한 목록을 합친다
        self.assertEqual((found["corrigendaIn"][-1], found["corrigendaAsOf"]), (["에스토니아어"], ""))

    def test_an_act_whose_corrigenda_were_not_checked_does_not_read_as_having_none(self):
        self.assertEqual(rule_dates.corrected("32025R2546", [])["corrigenda"], [])                              # 확인했고 없다
        self.assertIsNone(rule_dates.corrected("32099R0001", [])["corrigenda"])                                # 확인하지 않았다
        found = rule_dates.corrected("32025R2546", [{"celex": "32025R2546R(01)", "date": "2027-01-08"}])
        self.assertEqual((found["corrigenda"], found["corrigendaIn"]), (["2027-01-08"], [None]))               # 목록에 없는 새 정오표는 언어를 모른다

    def test_an_amended_act_keeps_the_days_of_its_first_publication(self):
        dates = rule_dates.of({"official": "Implementing Regulation (EU) 2025/486"})
        self.assertEqual((dates["adopted"], dates["published"], dates["applies"]), ("2025-03-17", "2025-03-18", "2025-03-28"))

    def test_a_change_is_shown_even_when_its_text_was_not_stored(self):
        correction = {"celex": "32024R2649", "date": "2024-10-10", "title": "Commission Implementing Regulation (EU) 2024/2649 of 10 October 2024 correcting the Swedish language version of Implementing Regulation (EU) 2023/1773 laying down the rules"}
        dates = rule_dates.of({"official": "Implementing Regulation (EU) 2023/1773"}, [correction])
        self.assertEqual(dates["after"], [{"by": "2024/2649", "verb": "정정", "only": "스웨덴어", "published": ""}])   # 날짜를 모른다고 '없음'으로 보이지 않게

    def test_a_rule_in_force_without_an_eu_text_takes_its_days_from_the_steps(self):
        timeline = [{"date": "2026-03-18"}, {"date": "2026-12-14"}, {"date": "2027-01-01"}]
        steps = [{"key": "act", "state": "done", "events": [0]}, {"key": "made", "state": "done", "events": [1]}, {"key": "force", "state": "done", "events": [2]}]
        row = {"tone": "live", "timeline": timeline, "progress": {"steps": steps}}
        self.assertEqual(rule_dates.from_steps(row), {"adopted": "2026-03-18", "published": "", "applies": "2027-01-01", "force": "", "later": [], "after": None, "corrigenda": None, "corrigendaIn": [], "corrigendaAsOf": ""})
        self.assertIsNone(rule_dates.from_steps({**row, "tone": "progress"}))                                 # 시행 전에는 단계 표에 있다
        self.assertIsNone(rule_dates.from_steps({**row, "progress": {"steps": steps[:2]}}))                   # 시행된 날의 기록이 없으면 지어내지 않는다
        self.assertIsNone(rule_dates.from_steps({"tone": "live", "timeline": []}))

    def test_a_rule_without_a_stored_text_has_no_days(self):
        self.assertIsNone(rule_dates.of({"official": "COM(2025) 989 · 2025/0418(COD)"}))
        self.assertIsNone(rule_dates.of({"official": "Regulation (EU) 1999/1"}))


if __name__ == "__main__":
    unittest.main()
