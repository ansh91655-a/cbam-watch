"""규제 전체 화면의 나누기(site/js/views/rules/의 soon, moving, areas): 규제를 빠뜨리지 않는지, 날짜가 지난 뒤에도 차례가 맞는지."""
import json
import shutil
import subprocess
import unittest

SCRIPT = r"""
const { moving } = await import('./site/js/views/rules/moving.js');
const { byArea } = await import('./site/js/views/rules/areas.js');
const { soonest } = await import('./site/js/views/rules/soon.js');
const rule = (id, tone, more = {}) => ({ id, name: id, tone, stage: '', timeline: [], ...more });
const path = ['가', '나', '다'];
const all = [
  rule('early', 'progress', { path, at: 0 }), rule('late', 'progress', { path, at: 1 }), rule('bare', 'progress'),
  rule('passed', 'progress', { path, at: 1, nextDate: '2000-01-01' }), rule('far', 'progress', { path, at: 0, nextDate: '2999-02-01' }), rule('near', 'progress', { path, at: 0, nextDate: '2999-01-01' }),
  rule('base', 'live', { glance: { area: 'base' } }), rule('new', 'live'), rule('odd', 'live', { glance: { area: 'none' } }), rule('over', 'ended', { glance: { area: 'base' } }),
];
console.log(JSON.stringify({
  moving: moving(all).map((one) => one.id), soon: soonest(all).map((one) => one.id),
  areas: byArea(all, [{ code: 'base', name: '기본' }, { code: 'cost', name: '비용' }]).map((area) => [area.code, area.rules.map((one) => one.id)]),
}));
"""


@unittest.skipUnless(shutil.which("node"), "node가 없으면 화면의 셈은 시험하지 않는다")
class OverviewTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], capture_output=True, text=True)
        if done.returncode:
            raise AssertionError(done.stderr[-1500:])
        cls.seen = json.loads(done.stdout)

    def test_the_dated_ones_come_first_and_none_is_left_out(self):
        self.assertEqual(self.seen["soon"], ["near", "far"])
        self.assertEqual(self.seen["moving"][:2], ["near", "far"])
        self.assertEqual(sorted(self.seen["moving"]), ["bare", "early", "far", "late", "near", "passed"])   # 절차가 적혀 있지 않은 것도 놓는다

    def test_a_rule_without_an_area_goes_to_the_last_column(self):
        self.assertEqual(self.seen["areas"], [["base", ["base"]], ["other", ["new", "odd"]]])


if __name__ == "__main__":
    unittest.main()
