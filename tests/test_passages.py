"""해설서의 근거 문장(tools/publish/passages.py)과, 화면이 표시할 자리를 나누는 셈(site/js/views/handbook/passages.js)."""
import json
import pathlib
import shutil
import subprocess
import tempfile
import unittest

from tools.common.jsonio import read_json, write_json
from tools.publish import handbook, passages

KNOWN = {"acts": {"L1": {"name": "시험 규정"}}, "parts": {"L1": {"art-1": {"id": "art-1", "kind": "article", "ko": "제1조", "titleKo": "범위"}}}}
LAW = {"parts": [{"id": "art-1", "shapes": ["li", "li", "td:1:1:1", "p"], "blocks": [
    ["1. Goods shall be  declared by 30 September.", "1. 제품은 9월 30일까지 신고한다."],
    ["2. The declarant shall keep records. The records shall be complete.", "2. 신고인은 기록을 보관한다. 기록은 빠짐이 없어야 한다."],
    ["cell text here", "칸의 글"], ["Not translated yet.", ""]]}]}


def basis(*phrases, part="art-1", act="L1"):
    return {"act": act, "part": part, "contains": list(phrases)}


class PassagesTest(unittest.TestCase):
    def rows(self, *entries):
        laws = {"L1": {part["id"]: part for part in LAW["parts"]}}
        return passages.rows_of({"id": "s", "basis": list(entries)}, laws.get, KNOWN)

    def test_a_phrase_leads_to_its_paragraph_and_place(self):
        """빈칸이 달라도 찾고, 표시할 자리는 원래 글의 자리로 돌려준다."""
        row, = self.rows(basis("Goods shall be declared"))
        self.assertEqual((row["at"], row["label"], row["ko"]), (1, "시험 규정 제1조 범위", LAW["parts"][0]["blocks"][0][1]))
        (start, end), = row["marks"]
        self.assertEqual(row["en"][start:end], "Goods shall be  declared")

    def test_phrases_of_one_paragraph_share_a_row(self):
        row, = self.rows(basis("The records shall be complete.", "The declarant shall keep records."))
        self.assertEqual(row["at"], 2)
        self.assertEqual([row["en"][start:end] for start, end in row["marks"]], ["The declarant shall keep records. The records shall be complete."])   # 맞닿은 자리는 하나로 표시한다

    def test_cells_missing_phrases_and_other_sources_are_left_to_the_link(self):
        self.assertEqual(self.rows(basis("cell text here"), basis("nowhere"), basis("Goods", part="art-9"), basis("Goods", act="L2"), {"source": "web", "contains": ["Goods"]}), [])

    def test_a_paragraph_without_a_translation_says_so_by_leaving_it_out(self):
        row, = self.rows(basis("Not translated yet."))
        self.assertNotIn("ko", row)

    def test_each_chapter_gets_one_file_and_the_counts_reach_the_handbook(self):
        guide = {"chapters": [{"id": "a", "title": "장", "sections": [{"id": "s", "title": "절", "body": [], "basis": [basis("Goods shall be declared")]}, {"id": "t", "title": "절", "body": [], "basis": []}]},
                              {"id": "b", "title": "빈 장", "sections": [{"id": "u", "title": "절", "body": [], "basis": []}]}]}
        with tempfile.TemporaryDirectory() as folder:
            out = pathlib.Path(folder)
            write_json(out / "laws" / "L1.json", LAW)
            counts = passages.write(out, guide, KNOWN)
            self.assertEqual(counts, {"a.s": 1})
            self.assertEqual([file.name for file in (out / passages.FOLDER).iterdir()], ["a.json"])
            self.assertEqual(list(read_json(out / passages.FOLDER / "a.json", {})), ["s"])
        sections = [section for chapter in handbook.public(guide, KNOWN, counts)["chapters"] for section in chapter["sections"]]
        self.assertEqual([section.get("passages") for section in sections], [1, None, None])


@unittest.skipUnless(shutil.which("node"), "node가 없으면 화면의 셈은 시험하지 않는다")
class PiecesTest(unittest.TestCase):
    def test_the_text_is_cut_at_the_marks_and_stays_whole(self):
        script = ("import { pieces } from './site/js/views/handbook/passages.js';"
                  "console.log(JSON.stringify([pieces('abcdef', [[1, 3], [4, 6]]), pieces('abc', []), pieces('abc', [[0, 3]]), pieces('𝑆𝐸 = 𝐶 ∙ 𝐵', [[5, 10]])]));")
        done = subprocess.run(["node", "--input-type=module", "-e", script], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr[-800:])
        cut, plain, full, formula = json.loads(done.stdout)
        self.assertEqual([(one["text"], one["on"]) for one in cut], [("a", False), ("bc", True), ("d", False), ("ef", True)])
        self.assertEqual([(one["text"], one["on"]) for one in plain + full], [("abc", False), ("abc", True)])
        self.assertEqual([(one["text"], one["on"]) for one in formula], [("𝑆𝐸 = ", False), ("𝐶 ∙ 𝐵", True)])   # 식의 글자는 두 칸이지만 하나로 센다


if __name__ == "__main__":
    unittest.main()
