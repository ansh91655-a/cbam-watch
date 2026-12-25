"""문서가 스스로 적은 날짜(tools/originals/dates.py)와, 그 날짜를 화면에 적는 글(site/js/docs/dated.js)."""
import json
import pathlib
import subprocess
import tempfile
import unittest

from tools.common.jsonio import read_json
from tools.originals import dates


class CoverTest(unittest.TestCase):
    def test_the_forms_a_cover_uses(self):
        for text, day in (
            ("EUROPEAN COMMISSION\nBrussels, 14 August 2026\nGUIDANCE", "2026-08-14"),
            ("Questions and Answers\nLast updated on 15 October 2026\nOutline", "2026-10-15"),
            ("Version 18 March 2026\nFrequent questions", "2026-03-18"),
            ("report template\nVersion 18.12.2026 – V1.0 of", "2026-12-18"),
            ("Declarant Portal\nDate:\n\n17/11/2026\nStatus:", "2026-11-17"),
        ):
            self.assertEqual(dates.from_cover(text), day)

    def test_other_days_are_not_taken_for_the_date_of_the_document(self):
        for text in ("Regulation (EU) 2023/956 of 10 May 2023", "the transitional period (1 October 2023 to 31 December 2025)", "Brussels, 31 February 2026", "Version 2.0", ""):
            self.assertEqual(dates.from_cover(text), "")
        self.assertEqual(dates.from_cover("x" * dates.COVER + "Brussels, 14 August 2026"), "")     # 표지를 지난 자리

    def test_names(self):
        self.assertEqual([dates.from_name(name) for name in ("CBAM Benchmarks_20260206.xlsx", "template - V1.0 - 18.12.2026.xlsx", "TAXUD-2023-01189-01-00-EN-ORI-00.pdf", "values 06.08.xlsx", "x_20261340.pdf")],
                         ["2026-02-06", "2026-12-18", "", "", ""])

    def document(self, text, *received, filename="a.pdf"):
        path = pathlib.Path(tempfile.mkdtemp()) / "a.txt"
        path.write_text(text, encoding="utf-8")
        return {"filename": filename, "versions": [{"date": day, "text": str(path)} for day in received]}

    def test_the_latest_edition_decides(self):
        self.assertEqual(dates.issued(self.document("Brussels, 14 August 2026", "2026-11-10", "2026-12-01")), "2026-08-14")
        self.assertEqual(dates.issued(self.document("Brussels, 14 August 2026", "2026-08-01")), "")                                       # 받은 날보다 뒤
        self.assertEqual(dates.issued(self.document("", "2026-11-10", filename="20251208-list.pdf")), "2025-12-08")
        self.assertEqual(dates.issued(self.document("", "2026-11-10", "2026-11-23", filename="20251208-list.pdf")), "")                    # 같은 이름으로 다시 올린 문서
        renamed = self.document("", "2026-11-10", "2026-11-23", filename="20261120-list.pdf")
        renamed["versions"][0]["file"], renamed["versions"][1]["file"] = "files/a/20251208-list.pdf", "files/b/20261120-list.pdf"
        self.assertEqual(dates.issued(renamed), "2026-11-20")                                                                             # 새 이름으로 올린 새 판
        self.assertEqual(dates.issued({"filename": "20251208-list.pdf", "versions": []}), "")

    def test_the_stored_documents(self):
        """받아 둔 문서로 본다. 새 판이 올라와도 맞는 것만 견준다: 읽은 날짜는 모두 받은 날보다 앞이고, 가이던스에는 모두 날짜가 있다."""
        docs = list(read_json("originals/state.json", {"docs": {}})["docs"].values())
        found = {doc["id"]: dates.issued(doc) for doc in docs if doc.get("versions")}
        self.assertGreater(sum(bool(day) for day in found.values()), 15)
        for doc in docs:
            if str(doc.get("filename", "")).startswith("Guidance No."):
                self.assertRegex(found[doc["id"]], r"^20\d\d-\d\d-\d\d$", doc["filename"])


class DatedTest(unittest.TestCase):
    def test_the_day_we_received_it_is_named(self):
        script = """import { dated } from './site/js/docs/dated.js';
console.log(JSON.stringify([{ issued: '2026-08-14', received: '2026-11-10' }, { issued: '', received: '2026-11-10' }, { date: '2026-11-23' }, {}].map(dated)));"""
        seen = json.loads(subprocess.run(["node", "--input-type=module", "-e", script], capture_output=True, text=True, check=True).stdout)
        self.assertEqual(seen, ["2026-08-14", "2026-11-10 수집", "2026-11-23 수집", ""])


if __name__ == "__main__":
    unittest.main()
