"""월별 일정의 셈(site/js/calendar/agenda.js)을 node로 시험한다: 의무의 글 붙이기, 달 나누기, 지난 일정 가르기, 가장 가까운 일정."""
import json
import subprocess
import unittest
from pathlib import Path

from tools.publish import duties

ROOT = Path(__file__).resolve().parents[1]
CALENDAR = (ROOT / "site" / "js" / "calendar").as_uri()

EVENTS = [
    {"date": "2026-12-17", "title": "의견수렴 마감", "kind": "기한", "note": "마감일입니다."},
    {"date": "2026-12", "title": "가이던스 공개", "kind": "행사"},
    {"date": "2027-01-04", "title": "가격 게시", "kind": "가격"},
    {"date": "2027-01-01", "title": "보유의무 시작", "kind": "시행", "duty": "hold"},
    {"date": "2027-03-31", "title": "1분기 기준일", "kind": "기한", "duty": "q1"},
    {"date": "2027-06-30", "title": "2분기 기준일", "kind": "기한", "duty": "q2"},
]
DUTIES = [
    {"id": "hold", "date": "2027-01-01", "title": "보유의무 시작", "text": "시작합니다.", "roles": ["declarant"]},
    {"id": "q1", "date": "2027-03-31", "title": "1분기 기준일", "text": "절반을 보유합니다.", "roles": ["declarant"]},
    {"id": "q2", "date": "2027-06-30", "title": "2분기 기준일", "text": "절반을 보유합니다.", "roles": ["declarant", "verifier"]},
]
# 한 날에 겹친 기한
DAY = [
    {"date": "2027-01-01", "title": "적용 시작", "kind": "시행"},
    {"date": "2027-02-15", "title": "취소된 신고인의 제출", "kind": "기한"},
    {"date": "2027-09-30", "title": "3분기 기준일", "kind": "기한", "minor": True},
    {"date": "2027-09-30", "title": "첫 신고", "kind": "기한"},
    {"date": "2027-10-31", "title": "환매 요청", "kind": "기한"},
]


def run(body):
    code = (f"import * as a from '{CALENDAR}/agenda.js'; import {{ sameText }} from '{CALENDAR}/repeat.js';"
            f"const all = a.entriesOf({json.dumps(EVENTS)}, {json.dumps(DUTIES)}); const day = a.entriesOf({json.dumps(DAY)}, []); console.log(JSON.stringify({body}));")
    done = subprocess.run(["node", "--input-type=module", "-e", code], capture_output=True, text=True, check=True)
    return json.loads(done.stdout)


class AgendaTest(unittest.TestCase):
    def test_every_event_stays_and_duties_bring_their_text(self):
        rows = run("all.map((one) => [one.date, one.text, Boolean(one.duty)])")
        self.assertEqual(rows, [["2026-12", "", False], ["2026-12-17", "마감일입니다.", False], ["2027-01-01", "시작합니다.", True],
                                ["2027-01-04", "", False], ["2027-03-31", "절반을 보유합니다.", True], ["2027-06-30", "절반을 보유합니다.", True]])

    def test_role_keeps_only_its_duties(self):
        self.assertEqual(run("a.ofRole(all, 'verifier').map((one) => one.title)"), ["2분기 기준일"])
        self.assertEqual(run("a.ofRole(all, '').length"), len(EVENTS))

    def test_empty_months_are_joined(self):
        runs = run("a.monthRuns(all.filter((one) => one.date.startsWith('2027'))).map((one) => [one.months, one.entries.length])")
        self.assertEqual(runs, [[[1], 2], [[2], 0], [[3], 1], [[4, 5], 0], [[6], 1], [[7, 8, 9, 10, 11, 12], 0]])

    def test_only_this_year_is_split(self):
        self.assertEqual(run("(({ past, ahead }) => [past.length, ahead.length])(a.split(all.slice(0, 2), 2026, '2026-12-25'))"), [1, 1])
        self.assertEqual(run("(({ past, ahead }) => [past.length, ahead.length])(a.split(all.slice(2), 2027, '2026-12-25'))"), [0, 4])

    def test_the_first_year_shown_has_something_ahead(self):
        self.assertEqual(run("['2026-12-10', '2026-12-18', '2026-12-25', '2027-07-01'].map((now) => a.landingYear(all, now))"), [2026, 2027, 2027, 2027])   # 남은 것이 날짜 없는 일정뿐이어도 다음 해, 남은 일정이 없으면 올해

    def test_nearest_skips_events_without_a_day(self):
        self.assertEqual(run("[a.nearest(all, '2026-12-25').entry.date, a.nearest(all, '2026-12-25', '기한').entry.date]"), ["2027-01-01", "2027-03-31"])
        self.assertIsNone(run("a.nearest(all, '2030-01-01')"))

    def test_nearest_names_the_main_event_of_the_day(self):
        """같은 날에 분기마다의 기준일(minor)과 신고 기한이 있으면 신고 기한의 이름을 적고 나머지는 수로 적는다."""
        self.assertEqual(run("(({ entry, same }) => [entry.title, same])(a.nearest(day, '2027-07-10'))"), ["첫 신고", 1])
        self.assertEqual(run("(({ entry, same }) => [entry.title, same])(a.nearest(day, '2027-07-10', '기한'))"), ["첫 신고", 1])

    def test_top_cells_never_repeat_a_day(self):
        """맨 위의 세 칸: 가장 가까운 일정이 기한이면 그 뒤의 기한을, 신고일이 이미 적힌 날이면 신고의 칸을 뺀다."""
        cells = ("((up) => [up.next.entry.date, up.due && up.due.entry.date, up.later, up.goal && up.goal.duty.date])"
                 "(a.upNext(day, { duty: { date: '2027-09-30' }, past: false }, '%s'))")
        self.assertEqual(run(cells % "2026-12-25"), ["2027-01-01", "2027-02-15", False, "2027-09-30"])
        self.assertEqual(run(cells % "2027-02-01"), ["2027-02-15", None, True, "2027-09-30"])      # 그다음 기한이 곧 신고일
        self.assertEqual(run(cells % "2027-07-10"), ["2027-09-30", "2027-10-31", True, None])
        self.assertIsNone(run("a.upNext(day, null, '2030-01-01')"))

    def test_repeated_text_points_to_the_first(self):
        self.assertEqual(run("[...sameText(all).values()]"), ["1분기 기준일"])


class SiteDataTest(unittest.TestCase):
    def test_every_duty_is_also_an_event(self):
        """월별 일정은 일정의 목록만 돌므로, 사이트를 만들 때 의무가 하나도 빠지지 않고 일정에 들어가야 한다."""
        body = json.loads((ROOT / duties.SOURCE).read_text(encoding="utf-8"))
        shown = [(row["id"], row["date"]) for row in duties.public(body)["duties"]]
        self.assertEqual(sorted(shown), sorted((row["duty"], row["date"]) for row in duties.events(body)))


if __name__ == "__main__":
    unittest.main()
