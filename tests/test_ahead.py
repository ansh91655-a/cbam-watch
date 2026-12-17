"""첫 화면 '앞으로 12개월 일정'의 셈(site/js/calendar/ahead.js): 이번 달부터 열두 달의 띠와, 그 안의 일정을 날짜별로 묶기."""
import json
import shutil
import subprocess
import unittest

SCRIPT = r"""
import { groups, MAX_GROUPS, span } from './site/js/calendar/ahead.js';
const events = [
  { date: '2026-12-14', title: '지난 일정', kind: '행사' },
  { date: '2026-12-17', title: '오늘 마감', kind: '기한' },
  { date: '2027-01-01', title: '시행 하나', kind: '시행' },
  { date: '2027-01-01', title: '시행 둘', kind: '시행' },
  { date: '2027-02', title: '달까지만 적힌 일정', kind: '시행' },
  { date: '2027-02-01', title: '같은 달 1일 일정', kind: '시행' },
  { date: '2027-04-01', title: '가격 게시', kind: '가격' },
  { date: '2027-11-30', title: '열두 달 안의 끝', kind: '기한' },
  { date: '2027-12-01', title: '열두 달 밖', kind: '기한' },
];
const range = span('2026-12-17');
const found = groups(events, '2026-12-17');
console.log(JSON.stringify({
  months: range.months.map((one) => `${one.year}-${one.month}`),
  start: range.at('2026-12-01'), end: range.at('2027-12-01'),
  dates: found.map((group) => group.date), sizes: found.map((group) => group.events.length),
  max: MAX_GROUPS,
}));
"""


@unittest.skipUnless(shutil.which("node"), "node가 없다")
class AheadTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], capture_output=True, text=True, check=True)
        cls.out = json.loads(done.stdout)

    def test_the_band_runs_twelve_months_from_this_month(self):
        self.assertEqual(self.out["months"][0], "2026-12")
        self.assertEqual(self.out["months"][-1], "2027-11")
        self.assertEqual(len(self.out["months"]), 12)
        self.assertEqual((self.out["start"], self.out["end"]), (0, 1))

    def test_events_ahead_are_grouped_by_day(self):
        # 지난 일정, 가격 게시, 열두 달 밖은 빠지고, 같은 날과 달까지만 적힌 일정(그달 1일)은 하나로 묶인다
        self.assertEqual(self.out["dates"], ["2026-12-17", "2027-01-01", "2027-02-01", "2027-11-30"])
        self.assertEqual(self.out["sizes"], [1, 2, 2, 1])
        self.assertGreaterEqual(self.out["max"], 12)


if __name__ == "__main__":
    unittest.main()
