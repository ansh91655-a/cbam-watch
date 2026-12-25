"""움직임이 붙이는 표시(site/js/ui/motion.js)가 화면이 제 뜻으로 쓰는 이름과 겹치지 않는지 본다.

겹치면 motion.css가 그 화면의 내용을 숨겨 놓고 다시 보여 주지 않는다. 오류가 나지 않아 눈으로 볼 때까지 모른다.
"""
import re
import unittest
from pathlib import Path

SITE = Path(__file__).resolve().parents[1] / "site"
MOTION = SITE / "js" / "ui" / "motion.js"


class MotionTest(unittest.TestCase):
    def setUp(self):
        marks = re.search(r"const MARKS = \{([^}]*)\}", MOTION.read_text(encoding="utf-8")).group(1)
        self.names = re.findall(r'"(data-[a-z-]+)"', marks)

    def test_no_view_uses_the_marks_for_its_own_meaning(self):
        self.assertEqual(len(self.names), 3)
        for path in sorted(SITE.glob("js/**/*.js")):
            if path == MOTION:
                continue
            text = path.read_text(encoding="utf-8")
            for name in self.names:
                self.assertNotRegex(text, rf'"{name}"', f"{path.relative_to(SITE)}이 움직임의 표시 {name}를 씀")

    def test_waiting_things_are_hidden_without_clipping(self):
        """기다리는 동안 자기 자신을 다 잘라 두면 IntersectionObserver가 보이는 것으로 세지 않아 빈칸으로 남는다."""
        css = (SITE / "css" / "motion.css").read_text(encoding="utf-8")
        for name in self.names:
            for rule in re.findall(rf"^\s*\[{name}\] \{{([^}}]*)\}}", css, re.M):
                self.assertNotIn("clip-path", rule)


if __name__ == "__main__":
    unittest.main()
