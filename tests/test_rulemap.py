"""규제 화면의 구성도(data/rulemap.json, tools.publish.rulemap): 규제를 빠짐없이 한 번만 놓는지."""
import unittest

from tools.common.jsonio import read_json
from tools.publish import rulemap

BOOK = {"root": {"rule": "base", "name": "기본법", "also": [["change", "개정"]]},
        "rows": [{"name": "세부", "branches": [{"name": "산정", "rules": [["method", "산정 방법"]]}, {"name": "가격", "rules": [["price", "가격"]]}]}]}


def rules(*ids):
    return [{"id": one, "name": f"{one}의 긴 이름"} for one in ids]


class RulemapTest(unittest.TestCase):
    def test_every_rule_of_the_site_has_its_place(self):
        self.assertEqual(rulemap.problems(rulemap.load(), read_json("data/regulations.json")["regulations"]), [])

    def test_a_missing_an_unknown_and_a_doubled_rule_are_reported(self):
        book = {**BOOK, "rows": BOOK["rows"] + [{"name": "또", "branches": [{"name": "또", "rules": [["price", "가격"]]}]}]}
        found = rulemap.problems(book, rules("base", "change", "price", "new"))
        self.assertEqual(found, ["구성도에 없는 규제: new", "자료에 없는 규제가 구성도에 있음: method", "구성도에 두 번 놓임: price"])

    def test_a_short_name_that_still_says_draft_is_reported_once_the_rule_is_enacted(self):
        book = {"root": {"rule": "base", "name": "기본법"}, "rows": [{"name": "세부", "branches": [{"name": "신고", "rules": [["form", "신고서(안)"]]}]}]}
        named = lambda name: [{"id": "base", "name": "기본법"}, {"id": "form", "name": name}]
        self.assertEqual(rulemap.problems(book, named("신고서 이행규정(안)")), [])
        self.assertEqual(rulemap.problems(book, named("신고서 이행규정")), ["구성도의 짧은 이름이 옛 단계를 적고 있음: form 신고서(안)"])

    def test_a_new_rule_is_shown_in_the_last_branch_and_a_removed_one_is_left_out(self):
        body = rulemap.public(BOOK, rules("base", "change", "price", "new"))
        self.assertEqual([[branch["name"], [one["id"] for one in branch["rules"]]] for branch in body["rows"][0]["branches"]], [["가격", ["price"]], [rulemap.OTHER, ["new"]]])
        self.assertEqual(body["rows"][0]["branches"][1]["rules"][0]["name"], "new의 긴 이름")
        self.assertEqual(body["root"], {"id": "base", "name": "기본법", "also": [{"id": "change", "name": "개정"}]})

    def test_a_row_without_rules_disappears_and_without_the_basic_act_nothing_is_drawn(self):
        self.assertEqual(rulemap.public(BOOK, rules("base"))["rows"], [])
        self.assertIsNone(rulemap.public(BOOK, rules("price")))
        self.assertIsNone(rulemap.public({}, rules("base")))


if __name__ == "__main__":
    unittest.main()
