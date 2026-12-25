"""계산 근거와 가정의 갈래(site/js/views/calc/notetopics.js): 자료의 모든 글이 갈래를 갖는지, 글이 빠지거나 겹치지 않는지 본다. node로 돌려 본다."""
import json
import pathlib
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
BOOKS = ("calc.json", "ukcalc.json", "countries.json")
SCRIPT = """
import { readFileSync } from 'node:fs';
import { byTopic } from './site/js/views/calc/notetopics.js';
const books = JSON.parse(readFileSync(0, 'utf8'));
process.stdout.write(JSON.stringify(books.map((notes) => byTopic(notes).map((group) => [group.name, group.items.map((item) => item.key)]))));
"""


class NoteTopicTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.books = [json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))["notes"] for name in BOOKS]
        cls.books.append([{"key": "없는 열쇠"}, {"key": "factor"}, {"key": "없는 열쇠"}])
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], cwd=ROOT, input=json.dumps(cls.books), capture_output=True, text=True, timeout=60)
        if done.returncode:
            raise AssertionError(done.stderr)
        cls.got = json.loads(done.stdout)

    def test_every_note_has_a_topic_and_is_shown_once(self):
        for name, notes, groups in zip(BOOKS, self.books, self.got):
            self.assertNotIn("기타", [group for group, _ in groups], name)      # 새 글을 더하면 갈래도 함께 정한다
            shown = [key for _, keys in groups for key in keys]
            self.assertCountEqual(shown, [note["key"] for note in notes], name)

    def test_an_unknown_note_is_still_shown(self):
        self.assertEqual(self.got[-1], [["기타", ["없는 열쇠", "없는 열쇠"]], ["CBAM 계수", ["factor"]]])


if __name__ == "__main__":
    unittest.main()
