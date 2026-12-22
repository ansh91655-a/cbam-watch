"""일정선이 그리는 기간(site/js/calendar/span.js): 일정 화면의 달력상 한 해, 첫 화면의 이번 달부터 열두 달, 첫 신고 일정의 여러 해."""
import json
import shutil
import subprocess
import unittest

SCRIPT = r"""
import { ahead, day, monthSpan, yearSpan } from './site/js/calendar/span.js';
const next = ahead('2026-12-17');
const year = yearSpan(2027);
const long = monthSpan(2026, 11, 25);
console.log(JSON.stringify({
  months: next.months.map((one) => `${one.year}-${one.month}`), last: next.last,
  ends: [next.at('2026-12-01'), next.at('2027-12-01')],
  holds: ['2026-11-30', '2026-12-01', '2027-02', '2027-11-30', '2027-12-01'].map(next.holds),
  year: { first: year.months[0], last: year.last, size: year.months.length, mid: year.at('2027-07-02') },
  long: { first: long.months[0], end: long.months[24], last: long.last, holds: ['2026-11-30', '2026-12-01', '2028-12-31', '2029-01-01'].map(long.holds) },
  day: [day('2027-02'), day('2027-02-15')],
}));
"""


@unittest.skipUnless(shutil.which("node"), "node가 없다")
class SpanTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], capture_output=True, text=True, check=True)
        cls.out = json.loads(done.stdout)

    def test_ahead_runs_twelve_months_from_this_month(self):
        self.assertEqual(self.out["months"][0], "2026-12")
        self.assertEqual(self.out["months"][-1], "2027-11")
        self.assertEqual(self.out["last"], "2027-11-30")
        self.assertEqual(len(self.out["months"]), 12)
        self.assertEqual(self.out["ends"], [0, 1])
        self.assertEqual(self.out["holds"], [False, True, True, True, False])

    def test_a_calendar_year_is_january_to_december(self):
        self.assertEqual(self.out["year"]["first"], {"year": 2027, "month": 1})
        self.assertEqual(self.out["year"]["last"], "2027-12-31")
        self.assertEqual(self.out["year"]["size"], 12)
        self.assertAlmostEqual(self.out["year"]["mid"], 182 / 365, places=6)
        self.assertEqual(self.out["day"], ["2027-02-01", "2027-02-15"])

    def test_a_longer_span_crosses_the_years(self):
        self.assertEqual(self.out["long"], {"first": {"year": 2026, "month": 12}, "end": {"year": 2028, "month": 12}, "last": "2028-12-31", "holds": [False, True, True, False]})


if __name__ == "__main__":
    unittest.main()
