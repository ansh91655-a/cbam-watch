"""법령 문단의 꼴(tools.laws.outline): 단계와 번호, 표의 칸, 수식, 개정문의 상자. 짜임(tools.lawshape)을 짧게 지어 본다."""
import unittest

from tools.laws import catalog, corpus, outline


def laid(rows, marks=None, pictures=()):
    """[(자리, 글)]이나 [((번호의 자리, 번호), (글의 자리, 글))]로 조각 하나를 지어 꼴을 붙인다."""
    lines, places, blocks, at = [], [], [], []
    for row in rows:
        pieces = row if isinstance(row[0], tuple) else (row,)
        at.append(list(range(len(lines), len(lines) + len(pieces))))
        blocks.append(" ".join(text for _, text in pieces))
        for place, text in pieces:
            places.append(place)
            lines.append(text)
    part = {"title": "", "blocks": blocks, "at": at}
    return outline._attach(part, lines, {"start": 0, "places": places, "marks": marks or {}, "pictures": list(pictures)})


class Levels(unittest.TestCase):
    def test_items_take_the_level_of_the_source(self):
        part = laid([("p", "The following apply:"), (("m1", "(a)"), ("p1", "goods;")), (("m2", "(i)"), ("p2", "listed goods;")), (("m1", "(b)"), ("p1", "other goods."))])
        self.assertEqual(part["shapes"], ["p", "li", "li", "li"])
        self.assertEqual(part["indents"], [0, 1, 2, 1])
        self.assertEqual(part["leads"], ["", "(a)", "(i)", "(b)"])

    def test_numbered_paragraph_holds_what_follows_it(self):
        part = laid([("p#1", "1. By 30 September, the declarant shall submit:"), (("m1#1", "(a)"), ("p1#1", "a declaration;")), ("p#1", "That declaration shall be complete."), ("p#2", "2. The declaration shall contain the quantity.")])
        self.assertEqual(part["indents"], [1, 2, 1, 1])
        self.assertEqual(part["leads"], ["1.", "(a)", "", "2."])

    def test_numbers_written_in_the_text_are_read_too(self):
        part = laid([("p", "1. Scope:"), ("p", "(a) goods;"), ("p", "(i) listed;"), ("p", "(b) others.")])
        self.assertEqual(part["indents"], [1, 2, 3, 2])

    def test_i_after_h_is_a_letter(self):
        part = laid([("p", "(h) eighth;"), ("p", "(i) ninth;")])
        self.assertEqual(part["indents"], [1, 1])

    def test_closing_words_do_not_belong_to_the_last_paragraph(self):
        part = laid([("p", "1. It shall apply from 1 January 2026."), ("p", "This Regulation shall be binding in its entirety and directly applicable in all Member States.")])
        self.assertEqual(part["indents"], [1, 0])


class Shapes(unittest.TestCase):
    def test_cells_of_a_real_table(self):
        part = laid([("p@7.1.1.2.1.h", "Gas"), ("p@7.2.1.1.2", "N2O"), ("p@7.2.2", "265")])
        self.assertEqual(part["shapes"], ["th:1:1:1::s2x1", "td:1:2:1::s1x2", "td:1:2:2"])

    def test_table_that_holds_a_formula_is_not_a_table(self):
        part = laid([("p@3.1.1", "where"), ("p@3.1.2", "(Equation 4)")])
        self.assertEqual(part["shapes"], ["p", "formula"])

    def test_punctuation_alone_joins_the_line_before(self):
        part = laid([(("m1", "(a)"), ("p1", "the first")), ("p1", ";"), ("p", "End.")])
        self.assertEqual(part["shapes"], ["li", "tail", "p"])

    def test_marks_move_with_the_number_in_front(self):
        part = laid([(("m1", "(a)"), ("p1", "CO2 emissions"))], marks={1: [[2, 3, "sub"]]}, pictures=[[1, 13, "001.jpg", 20, 18, 0]])
        self.assertEqual(part["styles"], {0: [[6, 7, "sub"]]})
        self.assertEqual(part["blocks"][0][6:7], "2")
        self.assertEqual(part["pictures"], {0: [[17, "001.jpg", 20, 18, 0]]})


class Boxes(unittest.TestCase):
    def test_new_text_of_an_amendment(self):
        part = laid([("p", "Regulation (EU) 2023/956 is amended as follows:"), (("m1", "(1)"), ("p1", "in Article 2, paragraph 3 is replaced by the following:")),
                     ("p1", "‘3. This Regulation shall not apply to:"), ("p1", "(a) electricity;"), ("p1", "(b) hydrogen.’;"), (("m1", "(2)"), ("p1", "Article 4 is deleted."))])
        self.assertEqual(part["boxes"], [[2, 4, 1]])
        self.assertEqual(part["indents"], [0, 1, 1, 2, 2, 1])      # 상자 안의 단계는 상자에서 다시 센다

    def test_text_without_an_instruction_is_not_boxed(self):
        part = laid([("p", "‘Quoted’ words may start a paragraph.")])
        self.assertEqual(part["boxes"], [])


class RealActs(unittest.TestCase):
    """받아 둔 법령 모두에서: 문단과 꼴의 수가 같고, 번호는 글의 첫머리에 있고, 상자는 따옴표로 시작한다."""

    def test_every_paragraph_has_its_shape(self):
        shaped = 0
        for act in catalog.acts():
            for part in corpus.read(act):
                if "shapes" not in part:
                    continue
                shaped += 1
                size = len(part["blocks"])
                with self.subTest(act=act["id"], part=part["id"]):
                    self.assertEqual([size] * 3, [len(part["shapes"]), len(part["indents"]), len(part["leads"])])
                    self.assertEqual([], [text[:40] for text, lead in zip(part["blocks"], part["leads"]) if lead and not text.startswith(lead)])
                    self.assertEqual([], [box for box in part["boxes"] if not (0 <= box[0] <= box[1] < size and part["blocks"][box[0]].startswith("‘"))])
                    self.assertTrue(all(0 <= start < end <= len(part["blocks"][index]) for index, rows in part["styles"].items() for start, end, _ in rows))
        self.assertGreater(shaped, 0)


if __name__ == "__main__":
    unittest.main()
