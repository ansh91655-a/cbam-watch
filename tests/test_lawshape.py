"""법령 HTML의 짜임 읽기(tools.lawshape)와 옆의 파일, 그것을 받는 단계(tools.archive.structure)의 시험."""
import base64
import json
import os
import pathlib
import tempfile
import unittest

from tools.archive import structure
from tools.common.htmltext import parse
from tools.lawshape import code, html, side

PIXEL = "data:image/jpg;base64," + base64.b64encode(b"picture").decode()
OTHER = "data:image/png;base64," + base64.b64encode(b"other").decode()
JOURNAL = f"""<html><body><p class="oj-ti-art">Article 1</p><p class="oj-sti-art">Scope</p>
<div id="001.001"><p class="oj-normal">1.   This Regulation applies to CO<span class="oj-sub">2</span> <a href="#ntr1">(<span class="oj-super oj-note-tag">1</span>)</a>:</p>
<table width="100%" border="0"><tbody><tr><td><p class="oj-normal">(a)</p></td><td><p class="oj-normal">goods;</p>
  <table border="0"><tr><td><p>—</p></td><td><p>listed;</p></td></tr></table></td></tr></tbody></table></div>
<table border="0"><tr><td></td><td><p>2.</p></td><td><p>Second.</p></td></tr></table>
<p class="oj-ti-grseq-1">B.3.1. <span class="oj-italic">Method</span></p><p class="oj-ti-grseq-1">Unnumbered</p>
<p class="oj-ti-tbl">Table 1</p>
<table class="oj-table"><tr><td><p class="oj-tbl-hdr">Gas</p></td><td colspan="2"><p class="oj-tbl-hdr">Value</p></td></tr>
  <tr><td rowspan="2"><p>N<span class="oj-sub">2</span>O</p></td><td><p>265</p></td><td><p>t</p></td></tr><tr><td><p>—</p></td><td><p>x</p></td></tr></table>
<table class="oj-table"><tr><td><p><figure><img src="{PIXEL}" width="338.40000000000003" height="72" class="oj-formula"/></figure></p></td><td><p>(Equation 4)</p></td></tr></table>
<p class="oj-normal"><figure><img src="{OTHER}" width="30" height="20"/></figure> is the mass.</p>
<p class="oj-note">(1) Note.</p></body></html>"""
CONSOLIDATED = """<div><p class="title-article-norm">Article 2</p><p class="stitle-article-norm">Scope</p><p class="modref"><a href="x">▼M1</a></p>
<div class="norm"><span class="no-parag">3. </span><div class="norm inline-element"><p class="norm inline-element">Not to:</p>
<div class="grid-container grid-list"><div class="list grid-list-column-1"><span>(a) </span></div><div class="grid-list-column-2"><p class="norm">electricity.</p></div></div></div></div>
<p class="title-gr-seq-level-2">4.1. Values</p>
<table border="1"><tr><td style="font-weight: bold"><p class="tbl-norm">CN code</p></td></tr><tr><td><p class="tbl-norm">►M1 2523 ◄</p></td></tr></table></div>"""
OFFICE = """<div class="contentWrapper"><div class="content"><p class="Titrearticle"><span>Article 1</span></p><p class="li Point0"><span class="num">(1)</span><span>user</span></p>
<p class="Titrearticle">Table 1</p><p class="TableTitle">Data</p><table><tr><td><p class="Normal">Year</p></td></tr></table></div></div>"""


def places(text):
    found = html.read(text)
    return dict(zip(found.lines, found.places))


class ReaderTest(unittest.TestCase):
    def test_lines_are_the_stored_lines(self):
        for text in (JOURNAL, CONSOLIDATED, OFFICE):
            self.assertEqual(html.read(text).lines, parse(text, "")[1])   # 줄이 받아 둔 글과 똑같이 나뉘어야 자리를 맞출 수 있다

    def test_journal_levels(self):
        found = places(JOURNAL)
        self.assertEqual((found["Article 1"], found["Scope"]), ("art", "sub"))
        self.assertEqual((found["(a)"], found["goods;"], found["listed;"]), ("m1#1", "p1#1", "p2#1"))
        self.assertEqual((found["2."], found["Second."]), ("m1", "p1"))                       # 앞에 빈 칸이 있는 항목도 한 단계다
        self.assertEqual((found["B.3.1. Method"], found["Unnumbered"]), ("h3", "h4"))         # 번호의 마디 수가 단계이고, 번호가 없으면 그 다음 단계다
        self.assertEqual((found["Table 1"], found["(1) Note."]), ("cap", "note"))

    def test_journal_tables(self):
        found = places(JOURNAL)
        self.assertEqual((found["Gas"], found["Value"]), ("p@1.1.1.1.1.h", "p@1.1.2.2.1.h"))
        self.assertEqual((found["N2O"], found["265"], found["x"]), ("p@1.2.1.1.2", "p@1.2.2", "p@1.3.3"))   # 위 칸이 두 줄에 걸치면 다음 줄은 둘째 칸부터다

    def test_marks_and_pictures(self):
        found = html.read(JOURNAL)
        first = next(at for at, line in enumerate(found.lines) if line.startswith("1. This"))
        self.assertEqual([(found.lines[first][start:end], name) for start, end, name in found.marks[first]], [("2", "sub"), ("(1)", "ref")])
        rows = [(found.lines[picture["line"]], picture["at"], picture["width"], bool(picture.get("alone"))) for picture in found.pictures]
        self.assertEqual(rows, [("(Equation 4)", 0, 338.4, True), ("is the mass.", 0, 30.0, False)])        # 혼자 한 줄인 수식과, 글 안에 든 기호

    def test_consolidated(self):
        found = places(CONSOLIDATED)
        self.assertEqual((found["3."], found["Not to:"], found["(a)"], found["electricity."]), ("p#1", "p#1", "m1#1", "p1#1"))
        self.assertEqual((found["4.1. Values"], found["CN code"], found["►M1 2523 ◄"]), ("h2", "p@1.1.1.1.1.h", "p@1.2.1"))

    def test_office_document(self):
        found = places(OFFICE)
        self.assertEqual((found["Article 1"], found["(1)user"], found["Table 1"], found["Data"], found["Year"]), ("art", "p", "cap", "cap", "p@1.1.1"))

    def test_join_keeps_numbers_apart(self):
        whole = html.join([html.read(JOURNAL), html.read(CONSOLIDATED)])
        self.assertEqual(len(whole.lines), len(whole.places))
        tables = {code.read(place)["cell"]["table"] for place in whole.places if code.read(place)["cell"]}
        self.assertEqual(tables, {1, 2, 3})


class CodeTest(unittest.TestCase):
    def test_round_trip(self):
        for text in ("p", "m2", "p1#4", "h3", "p@3.1.2", "p@3.1.2.2.1.h", "note1#2"):
            spot = code.read(text)
            self.assertEqual(code.write(spot["kind"], spot["depth"], spot["group"], spot["cell"]), text)
        self.assertEqual(code.read("이상한 글")["kind"], "p")


class SideTest(unittest.TestCase):
    def setUp(self):
        self.old, self.folder = os.getcwd(), tempfile.TemporaryDirectory()
        os.chdir(self.folder.name)
        self.addCleanup(self.folder.cleanup)
        self.addCleanup(os.chdir, self.old)
        self.path = pathlib.Path("collected/archive/pages/eu-acts/32025R0001.txt")
        self.path.parent.mkdir(parents=True)

    def write(self, lines, head=("[주소] https://example.eu", "[받은 곳] http://publications.europa.eu/resource/celex/32025R0001", "")):
        self.path.write_text("\n".join([*head, *lines]) + "\n", encoding="utf-8")

    def test_saved_and_loaded(self):
        reader = html.read(JOURNAL)
        self.write(reader.lines)
        text = self.path.read_text(encoding="utf-8")
        data, files, why = side.assemble(side.body(text)[1], reader, "x")
        self.assertEqual((why, sorted(files)), ("", ["001.jpg", "002.png"]))
        side.save(self.path, data, files)
        found = side.load(self.path)
        self.assertEqual((found["start"], found["places"], [row[1:4] for row in found["pictures"]]), (3, reader.places, [[0, "001.jpg", 338.4], [0, "002.png", 30.0]]))
        self.assertEqual((found["folder"] / "001.jpg").read_bytes(), b"picture")
        self.write([*reader.lines[:-1], "(1) Changed."])
        self.assertIsNone(side.load(self.path))                                         # 글이 바뀌면 옛 짜임을 쓰지 않는다

    def test_trimmed_and_spaced_lines(self):
        reader = html.read(JOURNAL)
        kept = reader.lines[:-4] + ["[이 부속서의 나머지 3줄은 싣지 않음]", reader.lines[-1]]
        pairs, why = side.match(kept, reader)
        self.assertEqual((why, pairs[-2], pairs[-1]), ("", None, (len(reader.lines) - 1, 0)))
        office = html.read(OFFICE)
        pairs, why = side.match(["Article 1", "(1) user", "Table 1"], office)            # 번호 뒤에 빈칸을 넣어 받아 둔 글(tools.archive.pending)
        self.assertEqual((why, pairs), ("", [(0, 0), (1, 3), (2, 0)]))
        self.assertIn("줄이 맞지 않음", side.match(["Article 1", "Another line"], office)[1])

    def test_step_fetches_only_what_is_missing(self):
        reader = html.read(JOURNAL)
        self.write(reader.lines)
        index = {"entries": [{"celex": "32025R0001", "title": "표본 규정", "url": "https://example.eu", "textPath": str(self.path)}]}
        pathlib.Path("collected/archive/eu-acts.json").write_text(json.dumps(index), encoding="utf-8")
        asked = []

        def pages(address):
            asked.append(address)
            return [("", address, JOURNAL)], ""

        self.assertEqual(structure.crawl(fetch_pages=pages)["acts"], ["32025R0001"])
        self.assertEqual(structure.crawl(fetch_pages=pages), {"stored": 0, "same": 1, "acts": [], "failures": []})
        self.assertEqual(asked, ["http://publications.europa.eu/resource/celex/32025R0001"])
        self.write([*reader.lines[:-1], "(1) Changed."])
        self.assertIn("줄이 맞지 않음", structure.crawl(fetch_pages=pages)["failures"][0])


if __name__ == "__main__":
    unittest.main()
