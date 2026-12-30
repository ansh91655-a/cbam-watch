"""관보의 정오표 목록(sources/corrigenda.json)과 읽는 법(tools/laws/corrigenda.py)."""
import re
import unittest

from tools.archive import consolidated
from tools.common.jsonio import read_json
from tools.laws import corrigenda


class CorrigendaTest(unittest.TestCase):
    def test_the_list_agrees_with_the_daily_record(self):
        days = {entry["celex"]: entry["date"] for entry in read_json(consolidated.RELATED, {})["entries"]}
        for row in corrigenda.book()["rows"]:
            self.assertRegex(row["celex"], corrigenda.NUMBER)
            self.assertTrue(row["languages"] and all(re.fullmatch(r"[가-힣]+어", name) for name in row["languages"]), row)
            self.assertEqual(days.get(row["celex"], row["date"]), row["date"], row["celex"])

    def test_an_unknown_language_is_not_read_as_sparing_the_english_text(self):
        known, new = {"languages": ["독일어"]}, {"languages": None}
        self.assertTrue(corrigenda.spares_english([known]))
        self.assertFalse(corrigenda.spares_english([known, new]))
        self.assertFalse(corrigenda.spares_english([known, {"languages": ["영어", "독일어"]}]))
        self.assertFalse(corrigenda.spares_english([]))
        self.assertEqual(corrigenda.tongues([known, new, known]), ["독일어"])


if __name__ == "__main__":
    unittest.main()
