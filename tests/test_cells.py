"""표의 칸을 내용에 맞게 놓는 일(site/js/ui/cells.js)과 표의 꼴을 한 곳에서 정하는 짜임(site/css/table.css, tokens.css)."""
import json
import pathlib
import re
import shutil
import subprocess
import unittest

from tools.art import glass

CSS = pathlib.Path("site/css")
VALUES = ("--table-head", "--table-head-ink", "--table-head-line", "--table-edge", "--table-radius")
SCRIPT = """
const { columns, fits } = await import('./site/js/ui/cells.js');
const cases = JSON.parse(process.argv[1]);
console.log(JSON.stringify(cases.map(([head, rows]) => ({ kinds: columns(head, rows), fits: fits(head, rows) }))));
"""

# 글자를 모두 이은 것(<wbr>은 글자가 아니다)
TEXT = """
globalThis.document = { createElement: () => ({ parts: [], setAttribute() {}, append(one) { this.parts.push(one); }, set textContent(text) { this.parts = [text]; } }) };
const { cell, rowName } = await import('./site/js/ui/cells.js');
const words = (node) => (typeof node === 'string' ? node : node.parts.map(words).join(''));
console.log(JSON.stringify(JSON.parse(process.argv[1]).map((text) => [words(rowName(text)), words(cell(text, 'text'))])));
"""


def ask(cases, script=SCRIPT):
    done = subprocess.run(["node", "--input-type=module", "-e", script, "--", json.dumps(cases, ensure_ascii=False)], capture_output=True, text=True)
    if done.returncode:
        raise AssertionError(done.stderr[-1500:])
    return json.loads(done.stdout)


@unittest.skipUnless(shutil.which("node"), "node가 없으면 건너뛴다")
class ColumnsTest(unittest.TestCase):
    def test_each_column_is_read_by_what_it_holds(self):
        found = ask([
            [["연도", "계수"], [["2026년", "97.5%"], ["2027년", "95.0%"], ["2034년부터", "적용하지 않음"]]],
            [["부문", "2026년", "2027년"], [["시멘트", "10%", "20%"], ["비료", "1%", "1%"]]],
            [["법령", "정하는 것", "제정일"], [["가", "무게와 기록, 등록할 때 낼 정보를 비롯한 여러 가지를 정하는 규정", "2026년 7월 13일"], ["나", "경감", "2026년 12월 14일"]]],
            [["가스", "환산량"], [["N2O", "265톤"], ["CF4", "6,630톤"]]],
            [["부문", "코드"], [["수소", "2804 10"], ["전력", "2716 00 00"]]],
        ])
        self.assertEqual([one["kinds"] for one in found], [["text", "share"], ["text", "num", "num"], ["text", "text", "line"], ["text", "num"], ["text", "line"]])
        self.assertEqual([one["fits"] for one in found], [True, True, False, True, True])

    def test_one_number_among_words_does_not_make_a_number_column(self):
        self.assertEqual(ask([[["항목", "값"], [["가", "3"], ["나", "법령이 정한 값을 그대로 적용"], ["다", "정해지지 않음"]]]])[0]["kinds"], ["text", "text"])

    def test_the_handbook_tables_keep_every_share_between_zero_and_a_hundred(self):
        """막대는 100%를 가득 찬 것으로 그린다. 100%를 넘는 비율이 든 표가 생기면 막대로 그릴 수 없다."""
        tables = [section["table"] for chapter in json.loads(pathlib.Path("data/handbook.json").read_text(encoding="utf-8"))["chapters"] for section in chapter["sections"] if section.get("table")]
        shares = [table for table, one in zip(tables, ask([[table["head"], table["rows"]] for table in tables])) if "share" in one["kinds"]]
        self.assertTrue(shares)
        for table in shares:
            for row in table["rows"]:
                if re.fullmatch(r"[\d.]+%", row[1]):
                    self.assertLessEqual(float(row[1][:-1]), 100, row)

    def test_the_text_of_a_cell_is_the_text_of_the_data(self):
        """줄이 갈라지는 자리만 정하고 글자는 더하거나 빼지 않는다(찾기와 복사)."""
        texts = sorted({str(one) for chapter in json.loads(pathlib.Path("data/handbook.json").read_text(encoding="utf-8"))["chapters"] for section in chapter["sections"] if section.get("table")
                        for row in section["table"]["rows"] for one in row})
        self.assertTrue(any("(SI " in one for one in texts))
        for text, shown in zip(texts, ask(texts, TEXT)):
            self.assertEqual([one.replace("\u00a0", " ").replace("\u2060", "") for one in shown], [text, text])


class OnePlaceTest(unittest.TestCase):
    def test_the_look_of_tables_is_set_in_one_place(self):
        tokens = (CSS / "tokens.css").read_text(encoding="utf-8")
        table = (CSS / "table.css").read_text(encoding="utf-8")
        for name in VALUES:
            self.assertRegex(tokens, rf"{name}: ")
            self.assertIn(f"var({name})", table)
        for sheet in sorted(CSS.glob("*.css")):
            if sheet.name not in ("table.css", "handbook-print.css", "calc-paper.css"):   # 뒤의 둘은 종이에 찍을 때의 꼴이다
                for rule in re.findall(r"[^{}]*\.table-wrap(?!\.table-stack)[^{}]*\{[^}]*\}", sheet.read_text(encoding="utf-8")):
                    self.assertNotRegex(rule, r"(?:background|border|box-shadow|border-radius):", f"{sheet.name}: 표의 색과 테두리는 table.css에서 정한다")

    def test_the_header_row_is_readable_in_every_theme(self):
        for variant in glass.VARIANTS:
            values = glass.tokens(variant)
            self.assertGreaterEqual(glass.contrast(glass.color(values["--table-head-ink"]), glass.color(values["--table-head"])), 7, variant)

    def test_the_table_sheet_comes_before_the_screens(self):
        """화면마다의 열 너비와 쌓는 자리가 표의 바탕 꼴을 이긴다."""
        sheets = re.findall(r'href="css/([\w-]+\.css)"', pathlib.Path("site/index.html").read_text(encoding="utf-8"))
        self.assertEqual(sheets.index("table.css"), sheets.index("components.css") + 1)


if __name__ == "__main__":
    unittest.main()
