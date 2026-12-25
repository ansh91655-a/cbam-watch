"""첫 화면의 '앞으로 12개월 일정'에 이름을 적을 날을 고르는 셈(site/js/home/deadlines.js)."""
import json
import shutil
import subprocess
import unittest

SCRIPT = r"""
import { ahead } from './site/js/calendar/span.js';
import { daysIn, named, others } from './site/js/home/deadlines.js';
const now = '2026-12-26';
const events = [
  { date: '2027-01-01', kind: '시행', title: '영국' }, { date: '2027-01-01', kind: '기한', title: '적용 시작' }, { date: '2027-01-15', kind: '기한', title: '분기 의무', minor: true },
  { date: '2027-02-01', kind: '가격', title: '판매 시작' }, { date: '2027-03-31', kind: '행사', title: '회의' }, { date: '2027-09-30', kind: '기한', title: '신고' },
  { date: '2027-05', kind: '기한', title: '달만 적힌 것' }, { date: '2026-12-01', kind: '기한', title: '지난 것' }, { date: '2028-09-30', kind: '기한', title: '기간 밖' },
];
const days = daysIn(ahead(now), events, now);
console.log(JSON.stringify({ days: days.map((one) => [one.date, one.kind, one.title, one.more]), at: days.map((one) => one.at), three: named(days, 3).map((one) => one.date), four: named(days, 4).map((one) => one.date), all: named(days, 9).length, none: named([], 6), rest: others(days, named(days, 3), 1).map((one) => one.date), far: others(days, [], 9).map((one) => one.date), same: days[0].events.map((event) => event.title) }));
"""


@unittest.skipUnless(shutil.which("node"), "node가 없으면 화면의 셈은 시험하지 않는다")
class DeadlinesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], capture_output=True, text=True)
        if done.returncode:
            raise AssertionError(done.stderr[-1500:])
        cls.seen = json.loads(done.stdout)

    def test_only_days_ahead_within_the_span_are_marked(self):
        """분기마다 돌아오는 의무만 있는 날, 지난 날, 기간 밖의 날은 점을 찍지 않는다. 같은 날의 일정은 기한을 대표로 적고 나머지는 수로 적는다."""
        self.assertEqual(self.seen["days"], [["2027-01-01", "기한", "적용 시작", 1], ["2027-02-01", "가격", "판매 시작", 0], ["2027-03-31", "행사", "회의", 0], ["2027-05", "기한", "달만 적힌 것", 0], ["2027-09-30", "기한", "신고", 0]])

    def test_dots_follow_the_calendar(self):
        self.assertEqual(self.seen["at"], sorted(self.seen["at"]))
        self.assertTrue(all(0 <= at <= 1 for at in self.seen["at"]))

    def test_deadlines_are_named_first_and_kept_in_date_order(self):
        self.assertEqual(self.seen["three"], ["2027-01-01", "2027-05", "2027-09-30"])
        self.assertEqual(self.seen["four"], ["2027-01-01", "2027-02-01", "2027-05", "2027-09-30"])   # 모자라면 가까운 다른 날로 채운다
        self.assertEqual((self.seen["all"], self.seen["none"]), (5, []))

    def test_near_days_left_out_are_kept_aside(self):
        """기한이 아니어서 칸을 차지하지 못한 가까운 날은 따로 적는다."""
        self.assertEqual(self.seen["rest"], ["2027-02-01"])
        self.assertNotIn("2027-05", self.seen["far"])   # 달만 적힌 것은 언제인지 몰라 뺀다
        self.assertEqual(self.seen["same"], ["적용 시작", "영국"])   # 그날의 일정을 모두 적을 수 있게 넘긴다


if __name__ == "__main__":
    unittest.main()
