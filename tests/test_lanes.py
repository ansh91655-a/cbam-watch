"""일정선의 이름표를 놓는 셈(site/js/calendar/lanes.js)."""
import json
import shutil
import subprocess
import unittest

SCRIPT = r"""
import { arrange, fitLabels } from './site/js/calendar/lanes.js';
const size = { width: 1100, label: 172, gap: 14, lanes: 5 };
const at = (...centers) => centers.map((center) => ({ center }));
const samples = {
  far: arrange(at(0, 300, 600, 900), size),
  close: arrange(at(230, 363, 454, 638, 916, 1010), size),
  crowd: arrange(at(500, 520, 540, 560, 580, 600), size),
  edge: arrange(at(1090), size),
  narrow: arrange(at(50), { ...size, width: 160 }),
  fit: fitLabels(at(500, 520, 540, 560, 580, 600, 620, 640, 660, 680, 700, 720, 740), size),
  most: fitLabels(at(0, 300, 600, 900), size, 2),
};
console.log(JSON.stringify(samples));
"""
GAP, LABEL = 14, 172


@unittest.skipUnless(shutil.which("node"), "node가 없으면 화면의 셈은 시험하지 않는다")
class LanesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], capture_output=True, text=True)
        if done.returncode:
            raise AssertionError(done.stderr[-1500:])
        cls.seen = json.loads(done.stdout)

    def clean(self, placed):
        """이름표끼리 겹치지 않고, 어느 기둥도 다른 이름표를 가로지르지 않고, 모두 그림 안에 있다."""
        for one in placed:
            self.assertTrue(one["left"] >= 0 and one["right"] <= 1100 and one["right"] - one["left"] == LABEL, one)
            self.assertIn(one["center"], (one["left"], one["right"]))
            for other in placed:
                if other is one:
                    continue
                if other["lane"] == one["lane"]:
                    self.assertTrue(one["right"] + GAP <= other["left"] or other["right"] + GAP <= one["left"], (one, other))
                elif other["lane"] < one["lane"]:
                    self.assertFalse(other["left"] < one["center"] < other["right"], (one, other))   # 위 단의 기둥은 아래 단을 지나 내려온다

    def test_labels_never_touch_and_no_stem_crosses_a_label(self):
        for name in ("far", "close", "crowd", "fit"):
            self.assertTrue(self.seen[name], name)
            self.clean(self.seen[name])
        self.assertEqual({one["lane"] for one in self.seen["far"]}, {0})

    def test_a_label_near_the_end_turns_to_the_left(self):
        self.assertEqual([(one["flipped"], one["right"]) for one in self.seen["edge"]], [(True, 1090)])

    def test_what_does_not_fit_is_left_out(self):
        self.assertIsNone(self.seen["narrow"])
        self.assertLess(len(self.seen["fit"]), 13)
        self.assertIn(500, [one["center"] for one in self.seen["fit"]])               # 먼저 준 것이 자리를 얻는다
        self.assertEqual(sorted(one["center"] for one in self.seen["most"]), [0, 300])


if __name__ == "__main__":
    unittest.main()
