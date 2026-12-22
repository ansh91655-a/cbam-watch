"""늦게 돌거나 빠진 예약 실행: 알림이 물을 날, 화요일의 주간 작업, 빠진 주간 요약, 오래 읽지 못하는 출처."""
import datetime
import unittest

from tools.notify import run as notify
from tools.run import day_summary, health, rules_watch, week_items


class WatchDayTest(unittest.TestCase):
    def test_a_late_run_asks_about_the_day_before(self):
        self.assertEqual(notify.watch_day(datetime.datetime(2026, 12, 15, 2, 16)).isoformat(), "2026-12-14")
        self.assertEqual(notify.watch_day(datetime.datetime(2026, 12, 15, 11, 12)).isoformat(), "2026-12-15")


class WeeklyOnTuesdayTest(unittest.TestCase):
    def _missing(self, *runs):
        return day_summary.NO_WEEKLY in day_summary.summarize(list(runs), "2026-12-22")["problems"]

    def test_monday_or_tuesday_counts(self):
        self.assertTrue(self._missing())
        self.assertFalse(self._missing({"kind": "weekly", "startedAt": "2026-12-21T09:10:00+09:00"}))
        self.assertFalse(self._missing({"kind": "weekly", "startedAt": "2026-12-22T16:00:00+09:00"}))
        self.assertTrue(self._missing({"kind": "weekly", "startedAt": "2026-12-14T09:10:00+09:00"}))


class MissedWeeksTest(unittest.TestCase):
    DIGESTS = [{"id": "2026-11-30_2026-12-06", "from": "2026-11-30"}]

    def _missed(self, published, digests=None):
        item = {"id": "a", "published": published, "listed": published, "addedAt": published}
        return week_items.missed_weeks([item], self.DIGESTS if digests is None else digests, datetime.date(2026, 12, 21))

    def test_a_week_with_news_and_no_digest_is_missed(self):
        found = self._missed("2026-12-09")
        self.assertEqual([(row["id"], row["date"]) for row in found], [("2026-12-07_2026-12-13", "2026-12-14")])

    def test_last_week_quiet_weeks_and_weeks_before_the_first_digest_are_not(self):
        for published in ("2026-12-16", "2026-12-02", "2026-11-25"):
            self.assertEqual(self._missed(published), [], published)
        self.assertEqual(self._missed("2026-12-09", []), [])


class StaleSourcesTest(unittest.TestCase):
    STATUS = {"sources": {"old": {"failCount": 21, "note": "403"}, "new": {"failCount": 4, "note": "timeout"}, "ok": {"failCount": 0}}}

    def test_old_failures_are_told_once_a_week(self):
        self.assertEqual(len(health._source_problems(self.STATUS, {}, monday=False)), 1)
        monday = health._source_problems(self.STATUS, {}, monday=True)
        self.assertEqual(len(monday), 2)
        self.assertIn("old 21회", monday[0])


class OverdueRulesTest(unittest.TestCase):
    def test_a_passed_next_date_is_a_change_even_without_a_new_record(self):
        rules = [{"id": "uk", "next": "시행됩니다.", "nextDate": "2027-01-01"}, {"id": "later", "nextDate": "2027-06-30"}, {"id": "none", "nextDate": ""}]
        self.assertEqual([row["key"] for row in rules_watch.overdue(rules, "2027-01-02")], ["uk"])
        self.assertEqual(rules_watch.overdue(rules, "2027-01-01"), [])


if __name__ == "__main__":
    unittest.main()
