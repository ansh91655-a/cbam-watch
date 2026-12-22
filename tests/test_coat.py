"""개정 법령이 싸서 싣는 글의 겉 따옴표(tools/laws/coat.py)와, 그 글을 통합본의 번역에 맞추는 일(tools/laws/alike.py)."""
import unittest

from tools.laws import alike, coat, store

WHOLE = "‘3. By way of derogation from paragraph 1, the authorised CBAM declarant shall submit the declaration.’"
CLOSING = "Default values shall be listed in point 1 of Annex III.’;"
WORD = "‘goods’ means goods listed in Annex I;"


class SplitTest(unittest.TestCase):
    def test_the_quotation_marks_around_new_text_come_off(self):
        self.assertEqual(coat.split(WHOLE), ("‘", WHOLE[1:-1], "’"))
        self.assertEqual(coat.split(CLOSING), ("", CLOSING[:-2], "’;"))
        self.assertEqual(coat.split("‘(a) the name of the importer;")[0], "‘")   # 여러 문단을 싼 것의 첫 문단

    def test_quoted_words_and_apostrophes_stay(self):
        for text in (WORD, "the operator’s report", "the verification of operators’ emissions reports", "the mechanism (the ‘CBAM’).", "글 전체에 따옴표가 없다."):
            self.assertEqual(coat.split(text), ("", text, ""), text)

    def test_a_plural_possessive_does_not_close_the_quotation(self):
        text = "‘The operators’ emissions reports shall be verified.’"
        self.assertEqual(coat.split(text), ("‘", text[1:-1], "’"))
        self.assertEqual(coat.split("‘1. The operators’ emissions reports shall be verified.")[0], "‘")

    def test_the_three_parts_make_the_text_again(self):
        for text in (WHOLE, CLOSING, WORD, "“1. New text.”", "‘", "", "’"):
            self.assertEqual("".join(coat.split(text)), text)


class RestyleTest(unittest.TestCase):
    def test_the_marks_follow_the_source_of_the_paragraph(self):
        self.assertEqual(coat.restyle("‘수입자’란 다음을 말한다", "‘importer’ means", "“importer” means"), "“수입자”란 다음을 말한다")
        self.assertEqual(coat.restyle("“수입자”란 다음을 말한다", "“importer” means", "‘importer’ means"), "‘수입자’란 다음을 말한다")

    def test_mixed_or_equal_marks_are_left_alone(self):
        text = "‘수입자’란 “세관신고인”을 말한다"
        self.assertEqual(coat.restyle(text, "‘importer’ means “declarant”", "“importer” means"), text)
        self.assertEqual(coat.restyle("‘수입자’", "‘importer’", "‘importer’"), "‘수입자’")
        self.assertEqual(coat.restyle("수입자의 보고서", "the importer’s report", "the “importer”"), "수입자의 보고서")


class SameTextTest(unittest.TestCase):
    BASE = "3. By way of derogation from paragraph 1, the authorised CBAM declarant shall submit the declaration."
    KOREAN = "3. 제1항에도 불구하고, 승인된 CBAM 신고인은 신고서를 제출하여야 한다."

    def test_new_text_in_an_amending_act_takes_the_translation_of_the_consolidated_act(self):
        documents = [({"id": act, "group": "act"}, [{"id": "p1", "kind": "article", "label": "Article 1", "title": "", "blocks": blocks}])
                     for act, blocks in (("32023R0956", [self.BASE, self.BASE + " "]), ("32025R2083", [WHOLE]))]
        known = {store.key(self.BASE): self.KOREAN, store.key(self.BASE + " "): self.KOREAN, store.key(WHOLE): "‘3. 제1항에서 벗어나, 승인된 CBAM 신고인은 신고서를 제출하여야 한다.’"}
        self.assertEqual(alike.norm(WHOLE), alike.norm(self.BASE))
        changes, stuck, _ = alike.plan(documents, known, {})
        self.assertEqual(stuck, [])
        self.assertEqual(changes, {store.key(WHOLE): "‘" + self.KOREAN + "’"})


if __name__ == "__main__":
    unittest.main()
