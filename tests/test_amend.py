"""개정 조문 읽기(tools.laws.amend): 지시가 하는 일과, 목차에 보일 항목."""
import unittest

from tools.laws import amend


def part(rows, boxes=(), title=""):
    """[(번호, 글, 단계)]로 개정하는 조문 하나를 짓는다."""
    return {"title": title, "blocks": [f"{lead} {text}".strip() for lead, text, _ in rows], "leads": [lead for lead, _, _ in rows], "indents": [level for _, _, level in rows],
            "shapes": ["li" if lead else "p" for lead, _, _ in rows], "boxes": [list(box) for box in boxes]}


class Doing(unittest.TestCase):
    def test_what_an_instruction_does(self):
        for text, name in (("paragraph 3 is replaced by the following:", "대체"), ("the following Article is inserted:", "신설"), ("the following point (d) is added:", "추가"),
                           ("Article 5 is deleted.", "삭제"), ("the table is replaced and corrected as follows:", "정정"), ("Article 2 is amended as follows:", "개정"), ("Member States shall inform the Commission.", "")):
            with self.subTest(text=text):
                self.assertEqual(amend.doing(text), name)

    def test_which_act_is_amended(self):
        self.assertEqual(amend.subject(part([("", "Regulation (EU) 2023/956 is amended as follows:", 0)])), "2023/956")
        self.assertEqual(amend.subject(part([("", "In Article 3, the date is changed.", 0)], title="Amendments to Implementing Regulation (EU) 2025/486")), "2025/486")
        self.assertEqual(amend.subject(part([("", "This Regulation lays down rules.", 0)], title="Subject matter")), "")


class Entries(unittest.TestCase):
    ROWS = [("", "Regulation (EU) 2023/956 is amended as follows:", 0), ("(1)", "Article 2 is amended as follows:", 1), ("(a)", "paragraph 3 is replaced by the following:", 2), ("", "‘3. New text.’;", 2),
            ("(2)", "the following Article is inserted:", 1), ("", "‘Article 2a", 1), ("", "Text that is replaced by nothing.’;", 1), ("(3)", "Article 9 is deleted.", 1)]

    def setUp(self):
        self.found = amend.read(part(self.ROWS, boxes=[(3, 3, 2), (5, 6, 1)]))

    def test_marks(self):
        self.assertEqual(self.found["law"], "2023/956")
        self.assertEqual(self.found["does"], {2: "대체", 4: "신설", 7: "삭제"})      # 밑에 호가 이어지는 '개정'과 새 글 안의 말에는 달지 않는다

    def test_list_for_the_contents(self):
        self.assertEqual([(one["no"], one["name"], one["part"]) for one in self.found["entries"]],
                         [("(1)", "제2조 개정", "art-2"), ("(2)", "제2a조 신설", "art-2a"), ("(3)", "제9조 삭제", "art-9")])

    def test_ordinary_article_has_none(self):
        self.assertIsNone(amend.read(part([("1.", "The declaration shall be deleted from the registry.", 1)])))


if __name__ == "__main__":
    unittest.main()
