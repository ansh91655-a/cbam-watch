"""규제 화면의 '진행 단계와 날짜' 표(site/js/rules/phases.js, views/rules/phases.js)와 구성도(views/rules/map.js), 날짜 표(views/rules/dates.js)의 셈."""
import json
import shutil
import subprocess
import unittest

SCRIPT = r"""
import { readFileSync } from 'node:fs';
import { shortName } from './site/js/procedure/model.js';
import { PHASES, placeOf, phasesOf } from './site/js/rules/phases.js';
const { openRules } = await import('./site/js/views/rules/phases.js');
const { datedRules } = await import('./site/js/views/rules/dates.js');
const { numberOf, shortNames, when } = await import('./site/js/views/rules/map.js');
const book = JSON.parse(readFileSync('data/procedures.json', 'utf-8'));
const kind = (key) => book.kinds.find((one) => one.key === key);
const timeline = [{ date: '2026-02-01' }, { date: '2026-01-05' }, { date: '2026-06-01' }];
const rule = (steps) => ({ timeline, progress: { steps } });
const say = (rows) => rows.map((row) => [row.state, row.step, row.date, row.ahead, row.passed]);
const delegated = phasesOf(kind('delegated'), rule([{ key: 'draft', state: 'done', events: [0, 1] }, { key: 'feedback', state: 'done', events: [] }, { key: 'adoption', state: 'done', events: [2] }, { key: 'scrutiny', state: 'now', events: [] }, { key: 'publication', state: 'next', events: [] }, { key: 'entry', state: 'todo', events: [] }]));
const resources = phasesOf(kind('own-resources'), rule([{ key: 'proposal', state: 'done', events: [0] }, { key: 'ep-referral', state: 'now', events: [2] }]));
const joined = phasesOf(kind('cod'), rule([{ key: 'proposal', state: 'done', events: [0] }, { key: 'ep-mandate', state: 'done', events: [2] }, { key: 'council-position', state: 'now', events: [] }]));
const british = phasesOf(kind('uk-law'), rule([{ key: 'consult', state: 'done', events: [1] }, { key: 'act', state: 'done', events: [0] }, { key: 'made', state: 'done', events: [2] }, { key: 'laid', state: 'done', events: [] }, { key: 'force', state: 'next', events: [] }]));
const one = (id, tone, more = {}) => ({ id, tone, stage: '', timeline: [], progress: { kind: 'cod', passed: 1, total: 10, finished: false }, ...more });
const all = [one('early', 'progress'), one('late', 'progress', { progress: { kind: 'cod', passed: 8, total: 10, finished: false } }), one('far', 'progress', { nextDate: '2999-02-01' }), one('near', 'progress', { nextDate: '2999-01-01' }),
  one('gone', 'progress', { nextDate: '2000-01-01' }), one('dispute', 'progress', { progress: { kind: 'annulment', passed: 1, total: 4, finished: false } }), one('unknown', 'progress', { progress: { kind: 'nothing', passed: 1, total: 4, finished: false } }), one('bare', 'progress', { progress: null }), one('done', 'live', { progress: { finished: true } })];
const days = (id, tone, dates) => ({ id, tone, timeline: [], dates });
console.log(JSON.stringify({
  order: PHASES.map((phase) => phase.key),
  places: Object.fromEntries(book.kinds.map((one) => [one.key, [one.steps.map((step) => step.key), placeOf(one.key)]])),
  delegated: say(delegated), delegatedNames: Object.fromEntries(kind('delegated').steps.map((step) => [step.key, shortName(step)])), resources: say(resources), joined: say(joined), dispute: phasesOf(kind('wto-dispute'), rule([])), none: phasesOf(null, rule([])),
  open: openRules(all, book).map((row) => row.id), noBook: openRules(all, { kinds: [] }).length,
  british: british.map((row) => [row.state, row.date, row.beside && row.beside.date]),
  when: [when({ tone: 'ended', stage: '', timeline, dates: {} }), when({ tone: 'ended', stage: '', timeline: [{ date: '2026-11-12' }], dates: null }),
    when({ tone: 'progress', stage: '', timeline: [{ date: '2026-12-07' }, { date: '2026-12-15' }], progress: { steps: [{ key: 'ep-committee', state: 'done', events: [0] }, { key: 'ep-mandate', state: 'next' }] } }),
    when({ tone: 'progress', stage: '', timeline: [{ date: '2026-12-15' }], progress: null }),
    when({ tone: 'live', stage: '', timeline, nextDate: '2027-02-01', dates: { applies: '', force: '2025-12-25' } }), when({ tone: 'progress', stage: '', timeline, nextDate: '2027-04-12', nextTitle: '본회의 예정일(잠정)' }), when({ tone: 'adopted', stage: '', timeline, nextDate: '2027-01-01' })],
  dated: datedRules([days('ended', 'ended', {}), days('live', 'live', {}), days('nodate', 'live', null), days('moving', 'progress', {})]).map((row) => row.id),
  numbers: [numberOf({ tone: 'live', timeline: [], official: 'Regulation (EU) 2023/956 · 2021/0214(COD)' }), numberOf({ tone: 'progress', stage: '', timeline: [], official: 'COM(2025) 989 · 2025/0418(COD)' })],
  names: shortNames({ root: { id: 'a', name: '가', also: [{ id: 'b', name: '나' }] }, rows: [{ branches: [{ rules: [{ id: 'c', name: '다' }] }] }] }), unnamed: shortNames(null),
}));
"""


@unittest.skipUnless(shutil.which("node"), "node가 없으면 화면의 셈은 시험하지 않는다")
class PhasesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], capture_output=True, text=True)
        if done.returncode:
            raise AssertionError(done.stderr[-1500:])
        cls.seen = json.loads(done.stdout)

    def test_every_step_of_a_law_making_procedure_belongs_to_one_phase(self):
        for key, (steps, place) in self.seen["places"].items():
            if key in ("wto-dispute", "annulment"):   # 분쟁과 소송은 법령이 만들어지는 길이 아니다
                self.assertIsNone(place)
                continue
            put = [step for phase in self.seen["order"] for step in place.get(phase, [])]
            self.assertEqual(sorted(put), sorted(steps), f"{key}: data/procedures.json의 단계를 site/js/rules/phases.js의 PLACE에 맞춰야 함")

    def test_a_phase_shows_its_last_finished_step_and_what_is_under_way(self):
        rows, names = self.seen["delegated"], self.seen["delegatedNames"]
        self.assertEqual([(row[0], row[2], row[4]) for row in rows], [("done", "2026-02-01", True), ("done", "", True), ("now", "2026-06-01", False), ("next", "", False), ("todo", "", False)])
        self.assertEqual([row[1] for row in rows], [names["draft"], names["feedback"], names["adoption"], "", ""])   # 마친 단계의 이름
        self.assertEqual([row[3] for row in rows], ["", "", names["scrutiny"], names["publication"], ""])            # 진행 중이거나 다음인 단계의 이름

    def test_a_phase_the_procedure_does_not_have_is_marked(self):
        self.assertEqual([row[0] for row in self.seen["resources"]], ["done", "now", "todo", "skip", "todo"])
        self.assertFalse(self.seen["resources"][3][4])
        self.assertIsNone(self.seen["dispute"])
        self.assertIsNone(self.seen["none"])

    def test_the_institution_stays_where_the_name_would_be_ambiguous(self):
        self.assertTrue(self.seen["joined"][1][1].startswith("의회 "))
        self.assertTrue(self.seen["joined"][1][3].startswith("이사회 "))

    def test_the_dated_ones_come_first_then_the_most_advanced(self):
        self.assertEqual(self.seen["open"], ["near", "far", "late", "early", "gone"])   # 날짜가 지났으면 날짜 없는 것과 같이 다룬다

    def test_a_rule_that_does_not_fit_the_table_is_left_to_the_other_lists(self):
        self.assertFalse({"dispute", "unknown", "bare"} & set(self.seen["open"]))      # 시기로 나눌 수 없는 절차는 줄(lines.js)로 놓인다
        self.assertEqual(self.seen["noBook"], 0)                                       # 절차의 자료를 읽지 못하면 모두 줄로 놓인다

    def test_the_british_act_keeps_its_own_day_beside_the_regulations_made_under_it(self):
        self.assertEqual(self.seen["british"], [["skip", "", None], ["done", "2026-01-05", None], ["done", "2026-06-01", "2026-02-01"], ["skip", "", None], ["next", "", None]])

    def test_the_day_on_the_map_belongs_to_the_rule_itself(self):
        self.assertEqual(self.seen["when"], [None, {"date": "2026-11-12", "tail": ""},                                       # 끝난 법령에는 날짜를 적지 않고, 판결은 판결일을 적는다
                                             {"date": "2026-12-07", "tail": "최근 변경"}, {"date": "2026-12-15", "tail": "최근 변경"},   # 함께 다루는 다른 제안의 날짜가 섞이지 않는다
                                             {"date": "2025-12-25", "tail": "적용", "next": "2027-02-01"}, {"date": "2027-04-12", "tail": "다음 일정(잠정)"}, {"date": "2027-01-01", "tail": "다음 일정"}])

    def test_the_table_of_days_holds_rules_in_force_and_then_the_ended(self):
        self.assertEqual(self.seen["dated"], ["live", "ended"])

    def test_the_number_and_the_short_name_on_the_map(self):
        self.assertEqual(self.seen["numbers"], ["(EU) 2023/956", "COM(2025) 989"])
        self.assertEqual(self.seen["names"], {"a": "가", "b": "나", "c": "다"})
        self.assertEqual(self.seen["unnamed"], {})


if __name__ == "__main__":
    unittest.main()
