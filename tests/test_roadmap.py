"""첫 신고 일정(data/roadmap.json): 검사(tools/publish/roadmap.py)와, 화면이 쓰는 셈(site/js/roadmap/)."""
import copy
import json
import shutil
import subprocess
import unittest

from tools.common.jsonio import read_json
from tools.publish import duties, prepare, roadmap

SCRIPT = r"""
import { lanesOf } from './site/js/roadmap/bars.js';
import { calendarEvents, fileName, titleOf } from './site/js/roadmap/export.js';
import { goalOf, roleHref, roleOf, rowsOf, windowOf } from './site/js/roadmap/plan.js';

const roles = [{ key: 'declarant', name: '신고인·수입자', goals: ['first'], prices: '가격 설명' }, { key: 'operator', name: '제3국 사업자', goals: ['first'] }, { key: 'uk', name: '영국 수입자', goals: ['uk-1', 'uk-2'] }];
const base = { kind: '기한', schemeName: 'EU CBAM', who: '신고인', basis: '근거', link: 'https://example.org/act' };
const duties = [
  { ...base, id: 'begin', date: '2026-01-01', kind: '시행', title: '적용 시작', text: '글', roles: ['declarant', 'operator'] },
  { ...base, id: 'hold', date: '2027-03-31', title: '1분기 말', text: '글', roles: ['declarant'], repeat: 'quarter' },
  { ...base, id: 'hold-2027-q3', date: '2027-09-30', title: '3분기 말', text: '글', roles: ['declarant'], repeat: 'quarter' },
  { ...base, id: 'first', date: '2027-09-30', title: '첫 CBAM 신고서 제출', text: '글', supplier: '자료를 보냅니다.', verifier: '보고서를 냅니다.', roles: ['declarant', 'operator'], repeat: 'year' },
  { ...base, id: 'first-2028', date: '2028-09-30', title: '2027년분 신고서 제출', text: '글', roles: ['declarant', 'operator'], repeat: 'year' },
  { ...base, id: 'refund', date: '2027-10-31', title: '환매 요청', text: '글', roles: ['declarant'] },
  { ...base, id: 'late', date: '2028-01-31', title: '다음 해의 일', text: '글', roles: ['declarant'] },
  { ...base, id: 'uk-1', date: '2028-05-31', title: '첫 신고', text: '글', roles: ['uk'], schemeName: '영국 CBAM' },
  { ...base, id: 'uk-2', date: '2028-07-31', title: '두 번째 신고', text: '글', roles: ['uk'], schemeName: '영국 CBAM' },
];
const events = [
  { date: '2027-01-04', title: '2026년 4분기 CBAM 인증서 가격 게시 예정', kind: '가격', sourceName: 'EU 집행위원회', link: 'https://example.org/price' },
  { date: '2026-10-05', title: '2026년 3분기 CBAM 인증서 가격 게시', kind: '가격' },
  { date: '2027-01-11', title: '1주차 CBAM 인증서 가격 게시', kind: '가격' },
  { date: '2027-02-01', title: '설명회', kind: '행사' },
];
const day = '2026-12-23';
const see = (role, at = day) => {
  const goal = goalOf(role, duties, at);
  const span = windowOf(goal, at);
  const rows = rowsOf(role, duties, events, goal, span, at);
  return { goal: [goal.duty.id, goal.first, goal.past], months: [span.months[0], span.months.length, span.last], past: rows.past.map((row) => row.id), before: rows.before.map((row) => [row.id, row.goal, row.minor]), after: rows.after.map((row) => row.id), rows };
};
const [declarant, operator, uk] = roles;
const seen = { declarant: see(declarant), operator: see(operator), uk: see(uk), later: see(declarant, '2027-10-01'), ukLater: see(uk, '2028-06-01'), ended: see(uk, '2029-02-01') };
const periods = [
  { id: 'a', lane: 'term', roles: ['declarant'], from: '2026-01-01', to: '2026-12-31', title: '2026년 수입분' },
  { id: 'b', lane: 'term', roles: ['declarant'], from: '2027-01-01', to: '2027-12-31', title: '2027년 수입분' },
  { id: 'c', lane: 'next', roles: ['declarant'], from: '2027-02-01', to: '2028-09-30', title: '구매' },
  { id: 'd', lane: 'term', roles: ['declarant'], from: '2028-01-01', to: '2028-12-31', title: '2028년 수입분' },
  { id: 'e', lane: 'work', roles: ['uk'], from: '2028-01-01', to: '2028-01-31', title: '등록' },
];
const quarters = [['y', '2027-01-01', '2027-12-31'], ['q1', '2028-01-01', '2028-03-31'], ['q2', '2028-04-01', '2028-06-30'], ['q4', '2028-10-01', '2028-12-31']].map(([id, from, to]) => ({ id, from, to, lane: 'term', roles: ['uk'], title: id }));
const span = windowOf(goalOf(declarant, duties, day), day);
const price = seen.declarant.rows.before.find((row) => !row.duty);
const goalRow = seen.operator.rows.before.find((row) => row.goal);
console.log(JSON.stringify({
  roles: [roleOf('', roles).key, roleOf('uk', roles).key, roleOf('nobody', roles).key, roleOf('uk', [])], hrefs: [roleHref(roles, 'declarant'), roleHref(roles, 'uk')],
  ...Object.fromEntries(Object.entries(seen).map(([key, { rows, ...one }]) => [key, one])),
  none: goalOf({ goals: ['nothing'] }, duties, day),
  price: { text: price.text, basis: price.basis, href: price.href, duty: price.duty }, note: goalRow.note, bare: seen.declarant.rows.before.find((row) => row.goal).note, href: goalRow.href,
  lanes: lanesOf(periods, 'declarant', span).map(({ lane, bars }) => [lane, bars.map((bar) => [bar.id, bar.left, bar.width, bar.cut, bar.side, bar.tight])]), british: lanesOf(quarters, 'uk', windowOf(goalOf(uk, duties, day), day)).flatMap(({ bars }) => bars.map((bar) => [bar.id, bar.side, bar.tight])), empty: lanesOf([], 'declarant', span),
  titles: [titleOf(goalRow), titleOf(seen.uk.rows.before[0]), titleOf({ title: '이름', scheme: '' })], file: roles.map(fileName),
  events: calendarEvents([goalRow], 'https://example.org/site/index.html'),
}));
"""


class DataTest(unittest.TestCase):
    def setUp(self):
        self.body, self.duties, self.plan = read_json(roadmap.SOURCE, None), read_json(duties.SOURCE, None), read_json(prepare.SOURCE, None)

    def problems(self, body):
        return roadmap.problems(body, self.duties, self.plan)

    def period(self, body, name):
        return next(one for one in body["periods"] if one["id"] == name)

    def test_the_stored_roadmap_matches_the_legal_texts(self):
        self.assertEqual(self.problems(self.body), [])
        self.assertEqual(roadmap.stale(self.body, self.duties, self.body["asOf"]), [])

    def test_a_moved_period_is_reported_as_drift(self):
        body = copy.deepcopy(self.body)
        self.period(body, "certificates-2026")["from"] = "2027-02-02"
        found = self.problems(body)
        self.assertTrue(any("2027-02-02" in what and what.startswith(roadmap.DRIFT) for _, what in found))
        self.assertEqual(roadmap.blocking(found), [])                # 근거가 어긋난 것은 알리기만 한다
        body = copy.deepcopy(self.body)
        self.period(body, "import-2026")["evidence"]["contains"] = ["a sentence the regulation never had"]
        self.assertTrue(any(what.startswith(roadmap.DRIFT) for _, what in self.problems(body)))

    def test_shape_roles_and_facts_are_checked(self):
        body = copy.deepcopy(self.body)
        self.period(body, "import-2027")["from"] = "2026-06-01"       # 앞 기간과 겹친다
        self.period(body, "uk-2027")["text"] = "신고와 납부 기한은 2028년 6월 7일입니다."
        self.period(body, "uk-2027")["roles"] = ["uk", "nobody"]
        self.period(body, "report-2026")["link"] = ""
        body["roles"][0]["goals"] = ["uk-first-return"]
        body["roles"][1]["undated"] = ["o-nothing"]
        stop = [what for _, what in roadmap.blocking(self.problems(body))]
        for needed in ("기간이 겹침", "모르는 역할", "근거(basis)", "goals는 그 역할의", "undated에"):
            self.assertTrue(any(needed in what for what in stop), needed)
        self.assertTrue(any(where.startswith("기간 uk-2027") for where, what in self.problems(body) if "6월7일" in what))
        self.assertTrue(roadmap.blocking(roadmap.problems(None, self.duties, self.plan)))

    def test_the_day_must_be_in_the_quoted_phrases(self):
        days = {"2027-09-30"}
        self.assertTrue(roadmap.day_known("2027-09-30", ["By 30 September of each year"], days))     # 해마다의 기한은 의무 일정의 날짜와 맞춘다
        self.assertFalse(roadmap.day_known("2028-09-30", ["By 30 September of each year"], days))
        self.assertTrue(roadmap.day_known("2027-01-01", ["the reporting period shall be the calendar year"], days))
        self.assertFalse(roadmap.day_known("2027-01-31", ["the reporting period shall be the calendar year"], days))

    def test_the_next_return_must_be_known(self):
        self.assertEqual(roadmap.stale(self.body, self.duties, "2027-10-15"), [])
        late = roadmap.stale(self.body, self.duties, "2028-10-15")
        self.assertTrue(any("역할 uk" == where for where, _ in late))      # 영국의 신고는 자료에 적힌 데까지만 있다

    def test_the_words_about_the_first_return_are_told_once_every_first_return_has_passed(self):
        told = lambda body, day: [where for where, _ in roadmap.stale(body, self.duties, day) if where == "소개"]
        self.assertEqual(told(self.body, "2028-05-31"), [])       # 영국의 첫 신고 기한 당일까지
        self.assertEqual(told(self.body, "2028-06-01"), ["소개"])
        body = copy.deepcopy(self.body)
        body["lead"] = "역할을 선택하면 다음 신고까지의 일정을 확인할 수 있습니다."
        self.assertEqual(told(body, "2028-06-01"), [])

    def test_the_public_shape(self):
        public = roadmap.public(self.body, self.duties)
        self.assertEqual([role["key"] for role in public["roles"]], ["declarant", "operator", "verifier", "uk"])
        self.assertTrue(all(role["name"] and role["about"] for role in public["roles"]))
        self.assertTrue(all("evidence" not in period for period in public["periods"]))


@unittest.skipUnless(shutil.which("node"), "node가 없으면 화면의 셈은 시험하지 않는다")
class PlanTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], capture_output=True, text=True)
        if done.returncode:
            raise AssertionError(done.stderr[-1500:])
        cls.seen = json.loads(done.stdout)

    def test_the_address_picks_a_role(self):
        self.assertEqual(self.seen["roles"], ["declarant", "uk", "declarant", None])
        self.assertEqual(self.seen["hrefs"], ["#roadmap", "#roadmap-uk"])

    def test_the_goal_is_the_next_return(self):
        self.assertEqual(self.seen["declarant"]["goal"], ["first", True, False])
        self.assertEqual(self.seen["later"]["goal"], ["first-2028", False, False])      # 첫 신고가 지나면 다음 해의 신고
        self.assertEqual(self.seen["ukLater"]["goal"], ["uk-2", False, False])
        self.assertEqual(self.seen["ended"]["goal"], ["uk-2", False, True])             # 자료에 다음 신고가 없으면 마지막 것
        self.assertIsNone(self.seen["none"])

    def test_the_chart_runs_from_the_year_before_the_return(self):
        self.assertEqual(self.seen["declarant"]["months"], [{"year": 2026, "month": 1}, 24, "2027-12-31"])
        self.assertEqual(self.seen["uk"]["months"], [{"year": 2026, "month": 12}, 25, "2028-12-31"])   # 이번 달이 더 앞서면 이번 달부터
        self.assertEqual(self.seen["later"]["months"], [{"year": 2027, "month": 1}, 24, "2028-12-31"])

    def test_rows_are_split_at_today_and_at_the_goal(self):
        one = self.seen["declarant"]
        self.assertEqual(one["past"], ["begin"])
        self.assertEqual([row[0] for row in one["before"] if row[0] in ("hold", "hold-2027-q3", "first")], ["hold", "first", "hold-2027-q3"])   # 같은 날에는 목표를 먼저 적는다
        self.assertEqual([row for row in one["before"] if row[1]], [["first", True, False]])
        self.assertEqual(len(one["before"]), 4)                        # 분기 가격의 게시 예정일 하나를 함께 놓는다(지난 것, 주마다의 것, 행사는 놓지 않는다)
        self.assertEqual(one["after"], ["refund"])                     # 그림의 기간 뒤(late)는 놓지 않는다
        self.assertEqual([row[0] for row in self.seen["operator"]["before"]], ["first"])
        self.assertEqual(self.seen["uk"]["after"], ["uk-2"])

    def test_a_price_row_carries_its_own_text_and_address(self):
        price = self.seen["price"]
        self.assertEqual((price["text"], price["basis"], price["duty"]), ("가격 설명", "EU 집행위원회", False))
        self.assertTrue(price["href"].startswith("#calendar-2027.ev-2027-01-04-"))

    def test_a_role_gets_its_own_note(self):
        self.assertEqual(self.seen["note"], {"name": "생산자 준비 사항", "text": "자료를 보냅니다."})
        self.assertIsNone(self.seen["bare"])
        self.assertEqual(self.seen["href"], "#calendar-2027.duty-first")

    def test_periods_become_bars(self):
        self.assertEqual(self.seen["lanes"], [["term", [["a", 0, 50, False, "left", False], ["b", 50, 50, False, "left", False]]], ["next", [["c", 54.25, 45.75, True, "left", False]]]])
        # 짧은 띠가 이어지면 이름만 적고, 오른쪽 끝의 띠는 이름을 오른쪽에 맞춘다
        self.assertEqual(self.seen["british"], [["y", "left", False], ["q1", "left", True], ["q2", "left", False], ["q4", "right", False]])
        self.assertEqual(self.seen["empty"], [])

    def test_calendar_events_name_the_scheme_and_the_source(self):
        self.assertEqual(self.seen["titles"], ["첫 CBAM 신고서 제출", "[영국 CBAM] 첫 신고", "이름"])
        self.assertEqual(self.seen["file"], ["CBAM-일정-신고인-수입자.ics", "CBAM-일정-제3국-사업자.ics", "CBAM-일정-영국-수입자.ics"])
        event = self.seen["events"][0]
        self.assertEqual((event["id"], event["date"], event["url"]), ("first", "2027-09-30", "https://example.org/site/index.html#calendar-2027.duty-first"))
        self.assertEqual(event["text"].split("\n"), ["글", "생산자 준비 사항: 자료를 보냅니다.", "대상: 신고인", "근거: 근거", "https://example.org/site/index.html#calendar-2027.duty-first"])


if __name__ == "__main__":
    unittest.main()
