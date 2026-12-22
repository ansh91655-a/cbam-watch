"""다가오는 일정의 셈(site/js/calendar/upcoming.js)과 규제 한 줄(site/js/rules/latest.js), 소식의 종류(site/js/news/kind.js)."""
import json
import shutil
import subprocess
import unittest

SCRIPT = r"""
import { aheadByDay, firstDays, isAhead, weight } from './site/js/calendar/upcoming.js';
import { byInterest, latest } from './site/js/rules/latest.js';
import { kindLabel } from './site/js/news/kind.js';
const now = '2026-12-22';
const events = [
  { date: '2027-01-01', kind: '시행', title: '나' }, { date: '2026-12-14', kind: '행사', title: '지난 것' }, { date: '2026-12', kind: '기한', title: '이달' },
  { date: '2027-01-01', kind: '기한', title: '가' }, { date: '2026-12-22', kind: '행사', title: '오늘' }, { date: '2027-01-04', kind: '가격', title: '다' }, { date: '2026-11', kind: '기한', title: '지난달' },
  { date: '2027-01-01', kind: '행사', title: '라' },
];
const days = aheadByDay(events, now);
const rule = (id, more) => ({ id, name: id, tone: 'progress', timeline: [], ...more });
const rules = [
  rule('오래됨', { timeline: [{ date: '2025-10-06', text: '회부' }] }),
  rule('개정안', { nextDate: '2027-04-12', nextTitle: '개정안 본회의 예정일(잠정)', next: '긴 문장', timeline: [{ date: '2026-12-10', text: '승인' }] }),
  rule('지난 일정', { nextDate: '2026-12-01', next: '이미 지난 일', timeline: [{ date: '2026-09-15', text: '보도', press: true }, { date: '2026-09-01', text: '공식 기록' }] }),
  rule('가까움', { nextDate: '2027-01-01', next: '적용이 시작됩니다.' }),
];
console.log(JSON.stringify({
  ahead: events.map((event) => isAhead(event, now)),
  days: days.map((day) => [day.date, day.events.map((event) => event.title)]),
  some: firstDays(days, 3, 2).map((day) => [day.date, day.events.length, day.rest]),
  tight: firstDays(days.slice(2), 1, 5).map((day) => [day.date, day.events.length, day.rest]),
  lined: [0, 1].map((head) => firstDays(days, 6, 5, head).length),
  weights: ['기한', '시행', '입법', '행사', '가격', ''].map((kind) => weight({ kind })), minor: weight({ kind: '기한', minor: true }),
  order: byInterest(rules, now).map((one) => one.id),
  latest: rules.map((one) => latest(one, now)),
  none: latest(rule('빈 것'), now),
  kinds: [['입법', '입법 동향'], ['가격', '인증서·가격'], ['법령', '제도·법령'], ['소식', '기타'], ['법령', '배출량 산정'], ['원문 변경', '검증·인정'], ['', '기타']].map(([kind, topic]) => kindLabel(kind, topic)),
}));
"""


@unittest.skipUnless(shutil.which("node"), "node가 없으면 화면의 셈은 시험하지 않는다")
class UpcomingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], capture_output=True, text=True)
        if done.returncode:
            raise AssertionError(done.stderr[-1500:])
        cls.seen = json.loads(done.stdout)

    def test_past_days_are_left_out_and_a_month_lasts_until_its_end(self):
        self.assertEqual(self.seen["ahead"], [True, False, True, True, True, True, False, True])

    def test_events_of_one_day_are_grouped_with_deadlines_first(self):
        self.assertEqual(self.seen["days"], [["2026-12", ["이달"]], ["2026-12-22", ["오늘"]], ["2027-01-01", ["가", "나", "라"]], ["2027-01-04", ["다"]]])
        self.assertEqual(self.seen["weights"], [3, 2, 1, 1, 0, 1])
        self.assertEqual(self.seen["minor"], 0.5)   # 분기마다 돌아오는 기한은 같은 날의 다른 기한과 시행의 뒤에 적는다

    def test_the_panel_stops_at_its_size_but_never_stays_empty(self):
        self.assertEqual(self.seen["some"], [["2026-12", 1, 0], ["2026-12-22", 1, 0]])        # 다음 날의 두 건을 더하면 세 건을 넘는다
        self.assertEqual(self.seen["tight"], [["2027-01-01", 3, 0]])                           # 첫 날은 몇 건이든 싣는다
        self.assertEqual(self.seen["lined"], [4, 2])   # 날짜를 적는 자리까지 셈하면 덜 싣는다

    def test_a_rule_says_its_next_date_or_what_changed_last(self):
        old, bill, passed, soon = self.seen["latest"]
        self.assertEqual(bill, {"label": "다음 일정", "date": "2027-04-12", "text": "본회의 예정일(잠정)"})   # 규제 이름은 되풀이하지 않는다
        self.assertEqual(soon["text"], "적용이 시작됩니다.")
        self.assertEqual(old, {"label": "최근 변경", "date": "2025-10-06", "text": "회부"})
        self.assertEqual(passed, {"label": "최근 변경", "date": "2026-09-01", "text": "공식 기록"})            # 지난 다음 일정은 쓰지 않고, 보도보다 공식 기록을 적는다
        self.assertIsNone(self.seen["none"])
        self.assertEqual(self.seen["order"], ["가까움", "개정안", "지난 일정", "오래됨"])

    def test_a_kind_already_in_the_topic_is_not_repeated(self):
        self.assertEqual(self.seen["kinds"], ["", "", "", "", "법령", "원문 변경", ""])


if __name__ == "__main__":
    unittest.main()
