"""영국 정부 문서 받아 두기(tools/archive/ukvalues.py): 무엇을 다시 읽고 무엇을 그대로 두는지."""
import pathlib
import tempfile
import unittest
from unittest import mock

from tools.archive import store, ukvalues
from tools.common.jsonio import read_json

BOOK = dict(ukvalues.BOOKS)["notice"]
CHILD = BOOK + "/default-values-notice-draft"
LONG = "<p>" + "The values apply to each good. " * 20 + "</p>"


class CrawlTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name) / "collected" / "archive"
        self.asked = []
        self.site = {
            BOOK: {"title": "Force of law notices", "description": "No further changes are expected before they come into force.", "public_updated_at": "2026-12-18T11:08:35+00:00",
                   "details": {"body": "<p>These documents are in draft &amp; have not yet commenced.</p>" + LONG, "attachments": [{"url": CHILD, "attachment_type": "html"}, {"url": "/x.odt", "attachment_type": "file"}]}},
            CHILD: {"title": "Default Values Notice (Draft)", "public_updated_at": "2026-12-18T11:08:35+00:00", "details": {"body": LONG}},
        }
        for where, name, stand in ((ukvalues, "ROOT", self.root), (store, "ROOT", self.root), (ukvalues, "SINGLE", []), (ukvalues, "BOOKS", [("notice", BOOK)]), (ukvalues.govuk, "_read", self.read)):
            held = mock.patch.object(where, name, stand)
            held.start()
            self.addCleanup(held.stop)

    def read(self, path):
        self.asked.append(path)
        found = self.site.get(path)
        return (found, "") if found else (None, "404")

    def text(self, name):
        return (self.root / "pages" / ukvalues.FOLDER / f"{name}.txt").read_text(encoding="utf-8")

    def test_the_cover_of_the_notices_is_kept_with_its_lead(self):
        found = ukvalues.crawl()
        self.assertEqual((found["pages"], found["failures"]), (2, []))
        cover = self.text("cover-notice")
        for line in ("[제목] Force of law notices", "No further changes are expected before they come into force.", "These documents are in draft & have not yet commenced."):
            self.assertIn(line + "\n", cover)
        self.assertEqual({row["name"] for row in read_json(self.root / ukvalues.INDEX)["pages"]}, {"cover-notice", "notice-default-values-notice-draft"})

    def test_an_unchanged_cover_spares_the_documents_inside(self):
        ukvalues.crawl()
        self.asked.clear()
        self.assertEqual(ukvalues.crawl()["reread"], [])
        self.assertEqual(self.asked, [BOOK])

    def test_a_changed_cover_is_read_again_and_a_removed_document_leaves_the_list(self):
        ukvalues.crawl()
        final = BOOK + "/default-values-notice"
        self.site[final] = {**self.site.pop(CHILD), "title": "Default Values Notice"}
        self.site[BOOK] = {**self.site[BOOK], "public_updated_at": "2027-01-01T00:05:00+00:00",
                           "details": {"body": "<p>These documents came into force on 1 January 2027.</p>" + LONG, "attachments": [{"url": final, "attachment_type": "html"}]}}
        self.assertEqual(sorted(ukvalues.crawl()["reread"]), ["cover-notice", "notice-default-values-notice"])
        self.assertNotIn("in draft", self.text("cover-notice"))
        self.assertEqual({row["name"] for row in read_json(self.root / ukvalues.INDEX)["pages"]}, {"cover-notice", "notice-default-values-notice"})

    def test_a_day_without_an_answer_keeps_what_is_stored(self):
        ukvalues.crawl()
        self.site.clear()
        found = ukvalues.crawl()
        self.assertEqual(found["pages"], 2)
        self.assertEqual(len(found["failures"]), 1)


if __name__ == "__main__":
    unittest.main()
