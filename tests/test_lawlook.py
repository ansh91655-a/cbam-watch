"""규정 원문의 자료에 싣는 꼴(tools.laws.look)과, 첨자와 기호 그림의 자리를 번역에서 찾는 일(tools.laws.dress)."""
import unittest

from tools.laws import dress, look


def spans(text, rows):
    return [(text[start:end], name) for start, end, name in rows]


class Styles(unittest.TestCase):
    def test_subscript_inside_a_word(self):
        en, ko = "Emissions of CO2 are expressed in t CO2e.", "CO2 배출량은 t CO2e로 표시한다."
        at = en.index("CO2") + 2
        self.assertEqual(spans(ko, dress.styles(en, ko, [[at, at + 1, "sub"]])), [("2", "sub")])

    def test_subscript_set_apart_needs_the_word_before(self):
        en, ko = "where AL g is the level of good g", "여기서 AL g는 제품 g의 활동수준이다"
        at = en.index("AL g") + 3
        self.assertEqual(dress.styles(en, ko, [[at, at + 1, "sub"]]), [[ko.index("AL g") + 3, ko.index("AL g") + 4, "sub"]])

    def test_note_number_only_when_it_is_the_only_one(self):
        en = "the Directive (3) applies"
        row = [[en.index("("), en.index(")") + 1, "ref"]]
        self.assertEqual(spans("그 지침(3)을 적용한다", dress.styles(en, "그 지침(3)을 적용한다", row)), [("(3)", "ref")])
        self.assertEqual(dress.styles(en, "(3) 그 지침(3)을 적용한다", row), [])

    def test_whole_paragraph(self):
        self.assertEqual(dress.styles("Default values", "기본값", [[0, 14, "b"]]), [[0, 3, "b"]])
        self.assertEqual(dress.styles("Default values", "기본값", [[0, 14, "i"]]), [])      # 국문은 기울여 쓰지 않는다

    def test_item_number_is_not_a_variable(self):
        en, ko = "(i) the value i for good i", "(i) 제품 i의 값 i"
        at = en.index("value i") + 6
        self.assertNotIn([1, 2, "i"], dress.styles(en, ko, [[at, at + 1, "i"]], "(i)"))


class Pictures(unittest.TestCase):
    ROW = ["001.jpg", 20, 18, 0]

    def test_place_left_empty_before_a_particle(self):
        ko = "— 는 제품의 질량이다"
        self.assertEqual(dress.pictures("— is the mass of the goods", ko, [[2, *self.ROW]], "—"), [2])

    def test_end_of_the_text_stays_at_the_end(self):
        en, ko = "The mass is given by ", "질량은 다음과 같다: "
        self.assertEqual(dress.pictures(en, ko, [[len(en), *self.ROW]]), [len(ko)])

    def test_not_translated(self):
        self.assertEqual(dress.pictures("is the mass", "", [[0, *self.ROW]]), [])


class Public(unittest.TestCase):
    def part(self, **more):
        return {"id": "sec-1", "blocks": ["Steps:", "2. Log in.", "• open the page;", "• enter the code.", "Done:", "• close."], "shapes": ["p", "li1", "li1", "li1", "p", "li1"], **more}

    def test_bullets_under_a_number_go_one_level_in(self):
        part = self.part()
        row = look.public(part, [[text, text] for text in part["blocks"]])
        self.assertEqual(row["leads"], ["", "2.", "•", "•", "", "•"])
        self.assertEqual(row["indents"], [0, 1, 2, 2, 0, 1])

    def test_nothing_is_added_to_plain_text(self):
        self.assertEqual(look.public({"id": "x", "blocks": ["One."], "shapes": ["p"]}, [["One.", "하나."]]), {})

    def test_formula_without_a_picture_is_counted(self):
        part = {"id": "x", "blocks": ["(Equation 1)", "(Equation 2)"], "shapes": ["formula", "formula"], "pictures": {0: [[0, "001.jpg", 200, 40, 1]]}}
        self.assertEqual(look.public(part, [["(Equation 1)", "(식 1)"], ["(Equation 2)", "(식 2)"]])["formulas"], 1)

    def test_small_symbol_that_starts_a_sentence_is_inside_it(self):
        part = {"id": "x", "blocks": ["is the mass."], "shapes": ["li"], "pictures": {0: [[0, "001.jpg", 20, 18, 1]]}}
        self.assertEqual(look.public(part, [["is the mass.", "는 질량이다."]])["pictures"], {"0": [[0, 0, "001.jpg", 20, 18, 0]]})

    def test_links_only_to_parts_that_exist(self):
        part = {"id": "art-1", "title": "", "blocks": ["Regulation (EU) 2023/956 is amended as follows:", "(1) Article 2 is deleted.", "(2) Article 99 is deleted."],
                "shapes": ["p", "li", "li"], "indents": [0, 1, 1], "leads": ["", "(1)", "(2)"], "boxes": [], "styles": {}, "pictures": {}}
        homes = {"2023/956": {"id": "32023R0956", "parts": {"art-2"}, "holds": {"2025/2083"}}}
        row = look.public(part, [[text, ""] for text in part["blocks"]], homes, "2025/2083")
        self.assertEqual((row["base"], row["merged"], [one.get("part") for one in row["entries"]]), ("32023R0956", True, ["art-2", None]))


if __name__ == "__main__":
    unittest.main()
