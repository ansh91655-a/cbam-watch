"""앞말의 끝소리에 맞춰 붙이는 조사(site/js/ui/josa.js)."""
import json
import shutil
import subprocess
import unittest


@unittest.skipUnless(shutil.which("node"), "node가 없는 환경에서는 화면 코드를 시험하지 않는다")
class JosaTest(unittest.TestCase):
    def test_endings_follow_the_last_sound(self):
        script = """import('./site/js/ui/josa.js').then((m) => console.log(JSON.stringify([
          ['태국', '베냉', '콜롬비아'].map(m.topic), ['이행규정 (EU) 2026/1740', '이행규정 (EU) 2026/2865', '이행규정 (EU) 2025/2621', '이행규정 (EU) 2025/2083', '위임규정', '서울', '터키'].map(m.withRo)])));"""
        done = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(done.stdout), [["태국은", "베냉은", "콜롬비아는"],
                         ["이행규정 (EU) 2026/1740으로", "이행규정 (EU) 2026/2865로", "이행규정 (EU) 2025/2621로", "이행규정 (EU) 2025/2083으로", "위임규정으로", "서울로", "터키로"]])
