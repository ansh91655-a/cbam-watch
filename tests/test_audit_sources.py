"""게시한 소식의 근거를 저장소에서 찾는 도구."""
import json
import os
import pathlib
import tempfile
import unittest

from tools.run import audit_sources


class AuditSourcesTest(unittest.TestCase):
    def setUp(self):
        self.old, self.folder = os.getcwd(), tempfile.TemporaryDirectory()
        os.chdir(self.folder.name)
        pathlib.Path("archive").mkdir()
        pathlib.Path("feed").mkdir()
        pathlib.Path("body.txt").write_text("over 99% on 3 March 2026", encoding="utf-8")
        entries = [{"url": "https://a.example/1", "textPath": "body.txt"},
                   {"url": "https://b.example/list", "title": "탄소국경조정제도 설명회 개최", "date": "2026-03-03"},
                   {"url": "https://b.example/list", "title": "전혀 다른 공고", "date": "2026-03-03"}]
        pathlib.Path("archive/x.json").write_text(json.dumps({"entries": entries}), encoding="utf-8")
        pathlib.Path("feed/y.json").write_text(json.dumps({"items": [{"id": 1, "url": "https://c.example/1", "text": "EU carbon over 80 euros"}]}), encoding="utf-8")
        self.library = audit_sources.Library("archive", "feed")

    def tearDown(self):
        os.chdir(self.old)
        self.folder.cleanup()

    def _look(self, **item):
        kind, texts = self.library.evidence(item)
        return kind, texts, audit_sources.compare(item, kind, texts)

    def test_a_stored_text_is_compared_in_full(self):
        kind, _, wrong = self._look(link="https://a.example/1/", title="", summary="2026년 3월 4일에 99% 이상")
        self.assertEqual((kind, len(wrong)), (audit_sources.BODY, 2))

    def test_a_board_picks_the_alike_title_of_the_same_day(self):
        kind, texts, _ = self._look(link="https://b.example/list", title="탄소국경조정제도 설명회 개최", published="2026-03-03")
        self.assertEqual(kind, audit_sources.TITLE)
        self.assertIn("설명회", texts[0]["text"])

    def test_a_title_only_shows_different_bounds(self):
        kind, _, wrong = self._look(link="https://c.example/1", title="80유로 이상", summary="2026년 5월 5일")
        self.assertEqual((kind, len(wrong)), (audit_sources.TITLE, 1))

    def test_nothing_stored(self):
        self.assertEqual(self._look(link="https://d.example/", title="제목")[0], audit_sources.NONE)


if __name__ == "__main__":
    unittest.main()
