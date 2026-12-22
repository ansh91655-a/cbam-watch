"""그림의 셈 가운데 화면 요소를 다루지 않는 것: 관계도의 선(js/figure/wires.js), 한 해의 고리(js/figure/kinds/ring.js),
코드와 날짜의 줄바꿈(js/ui/format.js의 keepWhole), 때의 흐름의 날짜(js/figure/kinds/timeline.js), 규제를 단계로 나누기(js/rules/stages.js)."""
import json
import shutil
import subprocess
import unittest

from tools.common.jsonio import read_json

SCRIPT = r"""
import { readFileSync } from 'node:fs';
import { badge, head, path, route, sides } from './site/js/figure/wires.js';
import { angle, ringWhen, spreadOut } from './site/js/figure/kinds/ring.js';
import { byStage, stageOf, STAGES, underName } from './site/js/rules/stages.js';
import { bandYear, whenText } from './site/js/figure/kinds/timeline.js';
import { keepWhole } from './site/js/ui/format.js';

const box = (x, y, w = 100, h = 40) => ({ x, y, w, h });
const rules = JSON.parse(readFileSync('./data/regulations.json', 'utf8')).regulations;
const gaps = (list) => list.slice(1).map((one, at) => one - list[at]);

console.log(JSON.stringify({
  sides: [sides(box(0, 0), box(200, 0)), sides(box(200, 0), box(0, 0)), sides(box(0, 0), box(0, 100)), sides(box(0, 100), box(0, 0)), sides(box(0, 0), box(200, 0), 'b'), sides(box(0, 0), box(200, 0), null, 't')],
  straight: route(box(0, 0), box(200, 0)), bent: route(box(0, 0), box(200, 100)), corner: route(box(0, 0), box(200, 100), { out: 'r', into: 't' }),
  around: route(box(0, 0), box(0, 100), { out: 'r', into: 'r' }), lane: route(box(0, 0), box(200, 0), { lane: 1 }), placed: route(box(0, 0), box(200, 0), { outAt: 0.25, intoAt: 0.75 }),
  path: path([[0, 0], [50, 0], [50, 40], [100, 40]]), line: path([[0, 0], [100, 0]]), badge: badge([[0, 0], [10, 0], [10, 80], [40, 80]]), head: head([[0, 0], [100, 0]]),
  angles: [angle('01-01'), angle('07-02'), angle('12-31')], spread: gaps(spreadOut([100, 101, 102, 300])), kept: spreadOut([10, 50, 90]), order: spreadOut([10, 10, 10, 10]),
  when: [ringWhen({ dates: ['09-30'], edge: '까지' }), ringWhen({ dates: ['03-31', '06-30'], when: '각 분기 말' }), ringWhen({ dates: ['11-01'] })],
  codes: [keepWhole('2523 29 00'), keepWhole('7208 등 3개'), keepWhole('정정 (EU) 2026/1740'), keepWhole('2027년 9월 30일까지 3건'), keepWhole(null)],
  years: ['2027년', '2026년 7월~8월', '2026년 12월', '2026년분', '2027년부터', '2028년 1월 1일~2028년 3월 31일', '전환기간', null].map(bandYear),
  marks: [whenText({ date: '2027-02-01', edge: '부터' }), whenText({ date: '2027-02-01', edge: '부터' }, '2027년 '), whenText({ date: '2028-05-31' }, '2027년 '), whenText({ when: '2026년 7월부터 12월까지' }, '2026년 '), whenText({ when: '늦어도 2027년' }, '2027년 '), whenText({ when: '2026년' }, '2026년 ')],
  stages: STAGES.map((stage) => stage.key), counted: byStage(rules).map((stage) => [stage.key, stage.rules.map((rule) => rule.id)]), empty: byStage([]),
  odd: [stageOf({ tone: 'unknown' }), stageOf({})],
  names: [underName({ tone: 'live', kind: '이행규정', official: 'Implementing Regulation (EU) 2025/2547', stage: '시행 중' }), underName({ tone: 'progress', stage: '유럽의회 심의', kind: '규정' })],
}));
"""


@unittest.skipUnless(shutil.which("node"), "node가 없으면 그림의 셈은 시험하지 않는다")
class GeometryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], capture_output=True, text=True)
        if done.returncode:
            raise AssertionError(done.stderr[-1500:])
        cls.seen = json.loads(done.stdout)

    def test_a_wire_leaves_and_enters_on_the_facing_sides(self):
        self.assertEqual(self.seen["sides"], [["r", "l"], ["l", "r"], ["b", "t"], ["t", "b"], ["b", "t"], ["b", "t"]])

    def test_boxes_side_by_side_are_joined_by_one_straight_line(self):
        self.assertEqual(self.seen["straight"], [[100, 20], [200, 20]])
        self.assertEqual(self.seen["lane"], [[100, 38], [200, 38]])                       # 나란히 놓는 둘째 선
        self.assertEqual(self.seen["placed"], [[100, 10], [150, 10], [150, 30], [200, 30]])   # 변의 자리를 적으면 그 자리에서 나가고 들어간다

    def test_boxes_apart_are_joined_by_a_bent_line(self):
        self.assertEqual(self.seen["bent"], [[100, 20], [150, 20], [150, 120], [200, 120]])
        self.assertEqual(self.seen["corner"], [[100, 20], [250, 20], [250, 100]])
        self.assertEqual(self.seen["around"], [[100, 20], [118, 20], [118, 120], [100, 120]])   # 같은 쪽으로 나갔다 들어오면 바깥을 돈다

    def test_the_line_is_drawn_with_round_corners_and_a_head(self):
        self.assertEqual(self.seen["path"], "M0 0L41 0Q50 0 50 9L50 31Q50 40 59 40L100 40")
        self.assertEqual(self.seen["line"], "M0 0L100 0")
        self.assertEqual(self.seen["badge"], [10, 40])       # 가장 긴 토막의 가운데
        self.assertEqual(self.seen["head"], "M100 0L91 4.8L91 -4.8Z")

    def test_days_of_the_year_turn_into_angles(self):
        first, middle, last = self.seen["angles"]
        self.assertAlmostEqual(first, 0.493, 2)
        self.assertAlmostEqual(middle, 180, 0)
        self.assertAlmostEqual(last, 359.5, 1)
        self.assertEqual(self.seen["when"], ["9월 30일까지", "각 분기 말", "11월 1일"])

    def test_numbers_on_the_ring_are_pushed_apart(self):
        self.assertTrue(all(gap >= 11.4 for gap in self.seen["spread"]))
        self.assertEqual(self.seen["kept"], [10, 50, 90])     # 떨어져 있으면 그대로 둔다
        self.assertEqual(self.seen["order"], sorted(self.seen["order"]))

    def test_codes_and_dates_do_not_break_across_lines(self):
        self.assertEqual(self.seen["codes"], ["2523\u00a029\u00a000", "7208 등 3개", "정정 (EU)\u00a02026/1740", "2027년 9월\u00a030일까지 3건", ""])

    def test_a_date_does_not_repeat_the_year_of_its_band(self):
        self.assertEqual(self.seen["years"], ["2027년 ", "2026년 ", "2026년 ", "", "", "", "", ""])
        self.assertEqual(self.seen["marks"], ["2027년 2월 1일부터", "2월 1일부터", "2028년 5월 31일", "7월부터 12월까지", "늦어도 2027년", "2026년"])

    def test_every_rule_stands_in_exactly_one_stage(self):
        rules = {rule["id"]: rule for rule in read_json("data/regulations.json", {})["regulations"]}
        placed = [rule for _, inside in self.seen["counted"] for rule in inside]
        self.assertEqual(sorted(placed), sorted(rules))
        self.assertEqual([key for key, _ in self.seen["counted"]], [key for key in self.seen["stages"] if key in dict(self.seen["counted"])])   # 정한 순서대로, 빈 단계는 빼고
        self.assertEqual(self.seen["empty"], [])
        self.assertEqual(self.seen["odd"], ["progress", "progress"])
        for key, inside in self.seen["counted"]:
            for rule in inside:
                self.assertIn(rules[rule]["tone"], ("progress", "adopted") if key == "adopted" else (key,), rule)

    def test_the_line_under_a_name_is_the_number_or_the_stage(self):
        self.assertEqual(self.seen["names"], ["이행규정 (EU) 2025/2547", "유럽의회 심의"])


if __name__ == "__main__":
    unittest.main()
