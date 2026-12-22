"""늦게 돌거나 빠진 예약 실행: 늦은 수집을 부르는 일, 알림이 물을 날, 화요일의 주간 작업, 빠진 주간 요약, 오래 읽지 못하는 출처."""
import datetime
import unittest

from tools.collect import gate
from tools.notify import run as notify
from tools.run import day_summary, fresh_collect, health, rules_watch, week_items


class FreshCollectTest(unittest.TestCase):
    """07:05의 실행이 부르는 것: 오늘의 수집이 없으면 워크플로를 부르고 끝나기를 기다린다."""
    OLD, NEW = {"checkedAt": "2026-12-22T22:00:15+09:00"}, {"checkedAt": "2026-12-23T07:12:00+09:00"}

    def _ensure(self, statuses, runs, wait=100):
        """statuses와 runs는 물을 때마다 차례로 돌려줄 값(다 쓰면 마지막 값). 부른 횟수를 함께 돌려준다."""
        now, asked = [0], []
        turn = lambda rows: (lambda: rows.pop(0) if len(rows) > 1 else rows[0])
        code, _ = fresh_collect.ensure(wait, status=turn(statuses), run=turn(runs), begin=lambda: asked.append(1), day="2026-12-23",
                                       sleep=lambda seconds: now.__setitem__(0, now[0] + seconds), clock=lambda: now[0])
        return code, len(asked)

    def test_todays_collection_is_not_run_again(self):
        self.assertEqual(self._ensure([self.NEW], [(1, "completed", "success")]), (fresh_collect.DONE, 0))

    def test_a_missing_collection_is_started_and_awaited(self):
        runs = [(1, "completed", "success"), (1, "completed", "success"), (2, "in_progress", None), (2, "completed", "success")]
        self.assertEqual(self._ensure([self.OLD, self.NEW], runs), (fresh_collect.DONE, 1))   # 앞의 실행이 끝난 것을 새 실행이 끝난 것으로 보지 않는다

    def test_a_running_collection_is_awaited_not_doubled(self):
        self.assertEqual(self._ensure([self.OLD, self.NEW], [(2, "queued", None), (2, "completed", "success")]), (fresh_collect.DONE, 0))

    def test_time_out_and_failure_are_told_apart(self):
        self.assertEqual(self._ensure([self.OLD], [(1, "completed", "success"), (2, "in_progress", None)]), (fresh_collect.RUNNING, 1))
        self.assertEqual(self._ensure([self.OLD], [(1, "completed", "success"), (2, "completed", "failure")]), (fresh_collect.FAILED, 1))

    def test_the_gate_compares_days_in_korean_time(self):
        self.assertTrue(gate.collected_on(self.NEW, "2026-12-23"))
        self.assertFalse(gate.collected_on(self.OLD, "2026-12-23"))
        self.assertFalse(gate.collected_on(None, "2026-12-23"))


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
