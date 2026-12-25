"""고친 곳을 표시해 둔 이사회 문서에서 지운 글자를 빼고 읽는 일(tools.archive.marked)."""
import unittest

from tools.archive import fulltext, marked


def char(x, top=100.0, size=12.0):
    return {"object_type": "char", "x0": x, "x1": x + 5, "top": top, "bottom": top + size}


def bar(x0, x1, y, height=0.5):
    return {"object_type": "rect", "x0": x0, "x1": x1, "top": y, "bottom": y + height, "height": height, "width": x1 - x0}


class StruckTest(unittest.TestCase):
    def test_a_line_through_the_middle_strikes_the_letter_out(self):
        self.assertTrue(marked.crosses(char(10), bar(8, 40, 107)))
        self.assertFalse(marked.crosses(char(10), bar(8, 40, 111.8)))   # 밑줄
        self.assertFalse(marked.crosses(char(50), bar(8, 40, 107)))     # 옆 글자 위의 줄

    def test_wrapped_lines_of_a_cell_are_joined_but_listed_codes_keep_their_line(self):
        cell = "72 – Iron and steel\nExcept:\n7202 80 00 – Ferro-tungsten and ferro-silico-\ntungsten\n7202 21 00, 7202 29 – Ferro-silicon"
        self.assertEqual(marked.cell_lines(cell), ["72 – Iron and steel", "Except:", "7202 80 00 – Ferro-tungsten and ferro-silico-tungsten", "7202 21 00, 7202 29 – Ferro-silicon"])
        self.assertEqual(marked.cell_lines("ex 9401 79\n00 – Seats, with metal frames"), ["ex 9401 79 00 – Seats, with metal frames"])
        self.assertEqual(marked.cell_lines(", 9403\n10 – Metal furniture"), ["9403 10 – Metal furniture"])   # 앞의 말이 지워지고 남은 쉼표

    def test_a_cell_that_runs_over_the_page_belongs_to_the_row_before(self):
        before = [["7308 – Structures, roofs,"], ["Carbon dioxide"]]
        self.assertTrue(marked.continues([["roofing frameworks, of iron or steel"], []], before))
        self.assertFalse(marked.continues([["7309 00 – Reservoirs"], ["Carbon dioxide"]], before))
        self.assertFalse(marked.continues([["roofing frameworks"], []], None))

    def test_struck_letters_and_their_lines_leave_the_page(self):
        class Page:
            chars = [char(10), char(20), char(30)]
            rects = [bar(18, 27, 107), bar(8, 40, 111.8), bar(8, 40, 90, height=20)]   # 가운데 줄, 밑줄, 칸의 바탕

            def filter(self, keep):
                return [item for item in self.chars + self.rects if keep(item)]
        kept, struck = marked.without_struck(Page())
        self.assertEqual(struck, 1)
        self.assertEqual([item["x0"] for item in kept if item["object_type"] == "char"], [10, 30])
        self.assertEqual([item["top"] for item in kept if item["object_type"] == "rect"], [111.8, 90])

    def test_the_compromise_is_fetched_with_this_reader(self):
        self.assertIn(("downstream-compromise", "marked", "ST-16912-2026-INIT", "2023/956"), fulltext.TARGETS)


if __name__ == "__main__":
    unittest.main()
