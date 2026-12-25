"""가격 그림의 눈금(js/ui/chartaxis.js): 기간이 길거나 화면이 좁아도 이름이 겹치지 않는다."""
import json
import shutil
import subprocess
import unittest

SCRIPT = r"""
import { cutNote, timeTicks, valueAxis } from './site/js/ui/chartaxis.js';
const at = (iso) => Date.parse(`${iso}T00:00:00Z`);
const names = (from, to, wide, stacked) => timeTicks(at(from), at(to), wide, stacked).map((one) => [one.year, one.month].filter(Boolean).join(' '));
const gaps = [];
for (const months of [2, 7, 9, 19, 31, 60, 90]) for (const [wide, stacked, least] of [[170, true, 46], [250, true, 46], [520, false, 88], [1000, false, 88]]) {
  const to = Date.UTC(2026, months, 1);
  const list = timeTicks(at('2026-01-01'), to, wide, stacked).map((one) => (one.at - at('2026-01-01')) / (to - at('2026-01-01')) * wide);
  gaps.push(Math.min(...list.slice(1).map((x, index) => x - list[index]), 999) >= least * 0.9);      // 달의 길이가 28~31일이라 조금 다르다
}
console.log(JSON.stringify({
  now: names('2026-01-01', '2026-10-01', 1000, false),
  phone: names('2026-01-01', '2027-08-02', 170, true),
  weeks: names('2027-05-04', '2027-08-02', 250, true),
  gaps, axis: valueAxis([75.36, 75.28, 82.32]), cut: cutNote(valueAxis([75.36, 75.28, 82.32]), "유로"), whole: cutNote({ min: 0, max: 90 }, "유로"),
}));
"""


@unittest.skipUnless(shutil.which("node"), "node가 없음")
class ChartAxisTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], capture_output=True, text=True, timeout=60)
        if done.returncode:
            raise AssertionError(done.stderr[-2000:])
        cls.seen = json.loads(done.stdout)

    def test_names_of_the_months(self):
        self.assertEqual(self.seen["now"], ["2026년 1월", "4월", "7월", "10월"])
        self.assertEqual(self.seen["phone"], ["2026년 1월", "7월", "2027년 1월", "7월"])      # 좁은 화면에서는 여섯 달마다
        self.assertEqual(self.seen["weeks"], ["2027년 6월", "7월", "8월"])                   # 주간 가격 석 달

    def test_names_never_overlap(self):
        self.assertTrue(all(self.seen["gaps"]), self.seen["gaps"])

    def test_values(self):
        self.assertEqual(self.seen["axis"], {"min": 70, "max": 90, "ticks": [70, 75, 80, 85, 90]})
        self.assertEqual((self.seen["cut"], self.seen["whole"]), ("세로축은 70유로부터 표시합니다.", ""))   # 0에서 시작하지 않는 축은 밝힌다


if __name__ == "__main__":
    unittest.main()
