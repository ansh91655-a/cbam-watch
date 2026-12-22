"""영국 요율과 기본값 문서 받기(tools/archive/ukvalues.py)를 확인한다. 인터넷에 접속하지 않고, GOV.UK가 주는 꼴을 흉내 낸 자료로 본다."""
import os
import pathlib
import tempfile
import unittest
from unittest import mock

from tools.archive import ukvalues
from tools.common.jsonio import read_json

LONG = "<p>" + "The rates apply to imports into the United Kingdom. " * 6 + "</p>"
TABLE = "<table><thead><tr><th>Code</th><th>Value</th></tr></thead><tbody><tr><td>7601</td><td>2.058</td></tr></tbody></table>"


def document(title, stamp, body=LONG + TABLE, inside=()):
    return {"title": title, "public_updated_at": stamp, "first_published_at": "2026-10-16T09:00:00Z",
            "details": {"body": body, "attachments": [{"attachment_type": "html", "url": path} for path in inside] + [{"attachment_type": "file", "url": "https://assets.example/file.odt"}]}}


class Site:
    """경로마다 문서를 주는 흉내. 무엇을 몇 번 읽었는지 적어 둔다."""

    def __init__(self):
        self.pages, self.asked = {}, []
        for name, path in ukvalues.SINGLE:
            self.pages[path] = document(name, "2026-12-17T10:00:00Z")
        for prefix, path in ukvalues.BOOKS:
            child = f"{path}/{prefix}-table"
            self.pages[path] = document(prefix, "2026-10-16T10:00:00Z", inside=[child])
            self.pages[child] = document(f"{prefix} table", "2026-10-16T10:00:00Z")

    def read(self, path):
        self.asked.append(path)
        return (self.pages[path], "") if path in self.pages else (None, "404")


class UkValuesTest(unittest.TestCase):
    def setUp(self):
        self.site, self.back = Site(), os.getcwd()
        self.folder = tempfile.TemporaryDirectory()
        os.chdir(self.folder.name)
        self.addCleanup(self.folder.cleanup)
        self.addCleanup(os.chdir, self.back)
        patch = mock.patch.object(ukvalues.govuk, "_read", self.site.read)
        patch.start()
        self.addCleanup(patch.stop)

    def test_every_page_is_stored_twice(self):
        result = ukvalues.crawl()
        self.assertEqual(result["failures"], [])
        self.assertEqual(result["pages"], len(ukvalues.SINGLE) + len(ukvalues.BOOKS))
        for row in read_json(ukvalues.ROOT / ukvalues.INDEX, {})["pages"]:
            self.assertIn("<table>", pathlib.Path(row["htmlPath"]).read_text(encoding="utf-8"))
            self.assertIn("7601", pathlib.Path(row["textPath"]).read_text(encoding="utf-8"))

    def test_a_second_run_reads_only_the_covers(self):
        ukvalues.crawl()
        before = (ukvalues.ROOT / ukvalues.INDEX).read_text(encoding="utf-8")
        self.site.asked.clear()
        self.assertEqual(ukvalues.crawl()["reread"], [])
        self.assertEqual(set(self.site.asked), {path for _, path in ukvalues.SINGLE + ukvalues.BOOKS})
        self.assertEqual((ukvalues.ROOT / ukvalues.INDEX).read_text(encoding="utf-8"), before, "달라진 것이 없으면 목록을 다시 쓰지 않는다")

    def test_a_changed_publication_is_read_again(self):
        ukvalues.crawl()
        prefix, path = ukvalues.BOOKS[0]
        child = f"{path}/{prefix}-table"
        self.site.pages[path] = document(prefix, "2027-01-05T10:00:00Z", inside=[child])
        self.site.pages[child] = document("new", "2027-01-05T10:00:00Z")
        self.assertEqual(ukvalues.crawl()["reread"], [ukvalues.name_of(prefix, child)])

    def test_an_unreachable_page_keeps_what_was_stored(self):
        ukvalues.crawl()
        path = ukvalues.SINGLE[0][1]
        del self.site.pages[path]
        result = ukvalues.crawl()
        self.assertEqual(len(result["failures"]), 1)
        self.assertIn(ukvalues.SINGLE[0][0], [row["name"] for row in read_json(ukvalues.ROOT / ukvalues.INDEX, {})["pages"]])

    def test_a_publication_with_a_missing_child_is_tried_again(self):
        prefix, path = ukvalues.BOOKS[1]
        child = f"{path}/{prefix}-table"
        kept = self.site.pages.pop(child)
        self.assertEqual(len(ukvalues.crawl()["failures"]), 1)
        self.site.pages[child] = kept
        self.assertEqual(ukvalues.crawl()["reread"], [ukvalues.name_of(prefix, child)])

    def test_empty_body_is_a_failure(self):
        self.site.pages[ukvalues.SINGLE[0][1]] = document("rates", "2026-12-17T10:00:00Z", body="")
        self.assertTrue(any("본문이 없음" in text for text in ukvalues.crawl()["failures"]))


if __name__ == "__main__":
    unittest.main()
