"""규제를 한눈에 보이게 하는 짧은 글(tools/publish/glance.py, data/glance.json): 적은 글의 검사, 사이트에 붙일 때 맞지 않게 된 것을 빼는 규칙, 상태 점검의 알림."""
import copy
import json
import pathlib
import unittest
from unittest import mock

from tools.publish import glance, regulations
from tools.run import rules_health

RULE = {
    "id": "r", "name": "가 규정", "official": "Regulation (EU) 2025/1", "stage": "제안 심의 중", "changedOn": "2026-12-20",
    "summary": "연간 50톤까지 의무를 면제하는 규정입니다.", "status": "2027년 2월 1일부터 판매합니다.", "next": "", "nextDate": "",
    "timeline": [{"date": "2026-10-05", "text": "3분기 가격 82.32유로가 공표되었습니다."}],
    "analysis": {"sources": [{"key": "a", "basis": "stored"}, {"key": "p", "basis": "press"}], "sections": [
        {"key": "content", "items": [{"label": "면제", "text": "수입자마다 연간 50톤까지 면제됩니다.", "refs": ["a"]}, {"text": "업계의 반발이 있었다고 언론이 보도했습니다.", "refs": ["p"]}]}]},
}
ENTRY = {
    "gist": "소량 수입자의 의무를 면제하는 규정", "area": "base",
    "facts": [{"value": "50톤", "label": "의무 면제 한도"}, {"value": "2027년 2월 1일", "label": "판매 시작일", "note": "제안 기준"}],
    "who": [{"role": "importer", "text": "연간 50톤을 넘으면 의무 대상"}],
    "heads": {"content.1": "수입자별 연간 50톤", "content.2": "업계가 반발했다는 보도"},
}


def stored(entry=ENTRY, rule=RULE, **more):
    """넣은 뒤의 꼴: 요지의 열쇠가 문단의 열쇠다"""
    items = dict(glance.spots(rule))
    return {**entry, "stage": rule["stage"], "asOf": "2026-12-25", "basis": glance.basis_of(rule), "heads": {glance.key_of(items[spot]["text"]): head for spot, head in entry["heads"].items()}, **more}


def row_of(rule):
    """규제 자료의 공개용 꼴에서 여기에 필요한 만큼"""
    return {"id": rule["id"], "analysis": {"sections": [{"items": [{"text": item["text"]} for item in section["items"]]} for section in rule["analysis"]["sections"]]}}


class CheckTest(unittest.TestCase):
    def problems(self, **more):
        return [what for _, what in glance.entry_problems(RULE, {**ENTRY, **more}, lambda text: [], {"overview.flow"})]

    def test_a_sound_entry_passes(self):
        self.assertEqual(self.problems(), [])
        self.assertEqual(self.problems(figure="overview.flow"), [])

    def test_a_number_or_a_date_must_be_in_the_rule(self):
        self.assertTrue(any("60" in what for what in self.problems(facts=[{"value": "60톤", "label": "면제 한도"}, ENTRY["facts"][1]])))
        self.assertTrue(any("수나 날짜" in what for what in self.problems(who=[{"role": "importer", "text": "2028년 3월 1일부터 의무 대상"}])))
        self.assertTrue(any("그 문단에 없는" in what for what in self.problems(heads={**ENTRY["heads"], "content.1": "분기마다 82.32유로"})))   # 요지는 그 문단에서만 찾는다

    def test_phrases_are_short_and_do_not_end_as_sentences(self):
        self.assertTrue(any("문장으로 끝맺음" in what for what in self.problems(gist="소량 수입자의 의무를 면제합니다")))
        self.assertTrue(any("자로 김" in what for what in self.problems(gist="가" * 60)))
        self.assertIn("비어 있음", self.problems(gist=""))

    def test_the_gist_must_outlive_a_change_of_stage(self):
        self.assertEqual(self.problems(gist="소량 수입자의 의무를 면제하는 개정안"), ["단계가 바뀌면 틀릴 말이 있음: 개정안"])

    def test_the_shape(self):
        self.assertTrue(any(what.startswith("area가") for what in self.problems(area="none")))
        self.assertTrue(any(what.startswith("facts가") for what in self.problems(facts=ENTRY["facts"][:1])))
        self.assertTrue(any("role이 겹치거나" in what for what in self.problems(who=ENTRY["who"] * 2)))
        self.assertIn("해설서에 없는 그림: none.none", self.problems(figure="none.none"))
        self.assertIn("요지가 없음", self.problems(heads={"content.1": "수입자별 연간 50톤"}))
        self.assertTrue(any("이름을 되풀이함" in what for what in self.problems(heads={**ENTRY["heads"], "content.1": "면제 한도는 연간 50톤"})))

    def test_a_paragraph_that_rests_on_the_press_says_so(self):
        self.assertTrue(any("언론 보도에만" in what for what in self.problems(heads={**ENTRY["heads"], "content.2": "업계의 반발"})))


class AttachTest(unittest.TestCase):
    def attach(self, rule, entry=None):
        return glance.attach(row_of(rule), rule, {"r": entry or stored()})

    def test_the_site_gets_the_words_and_the_headlines(self):
        row = self.attach(RULE)
        self.assertEqual((row["glance"]["gist"], row["glance"]["area"], len(row["glance"]["facts"])), (ENTRY["gist"], "base", 2))
        self.assertEqual(row["glance"]["who"], [{"role": "importer", "name": "EU 수입자·CBAM 신고인", "text": "연간 50톤을 넘으면 의무 대상"}])
        self.assertEqual([item["head"] for item in row["analysis"]["sections"][0]["items"]], ["수입자별 연간 50톤", "업계가 반발했다는 보도"])
        self.assertNotIn("asOf", row["glance"])

    def test_a_changed_paragraph_loses_its_headline(self):
        rule = copy.deepcopy(RULE)
        rule["analysis"]["sections"][0]["items"][0]["text"] = "수입자마다 연간 100톤까지 면제됩니다."
        items = self.attach(rule)["analysis"]["sections"][0]["items"]
        self.assertEqual([item.get("head") for item in items], [None, "업계가 반발했다는 보도"])

    def test_a_figure_that_left_the_rule_is_not_shown(self):
        rule = json.loads(json.dumps(RULE, ensure_ascii=False).replace("50톤", "100톤"))
        shown = self.attach(rule)["glance"]
        self.assertEqual((shown["facts"], shown["who"]), ([], []))   # 하나만 남으면 핵심 수치의 칸을 두지 않는다

    def test_words_bound_to_a_stage_go_when_the_stage_moves(self):
        rule = {**copy.deepcopy(RULE), "stage": "시행 중"}
        entry = stored(facts=[*ENTRY["facts"], {"value": "82.32유로", "label": "3분기 가격"}])
        self.assertEqual([fact["value"] for fact in self.attach(rule, entry)["glance"]["facts"]], ["50톤", "82.32유로"])   # '제안 기준'이 적힌 것만 빠진다

    def test_a_rule_without_words_stays_as_it_is(self):
        self.assertNotIn("glance", glance.attach(row_of(RULE), RULE, {}))


class TakenTest(unittest.TestCase):
    def test_what_is_taken_out_can_be_put_back(self):
        self.assertEqual(glance.taken(RULE, {"r": stored()}), {"r": ENTRY})

    def test_a_lost_headline_leaves_its_place_empty(self):
        rule = copy.deepcopy(RULE)
        rule["analysis"]["sections"][0]["items"][0]["text"] = "수입자마다 연간 100톤까지 면제됩니다."
        self.assertEqual(glance.taken(rule, {"r": stored()})["r"]["heads"], {"content.1": "", "content.2": "업계가 반발했다는 보도"})
        self.assertEqual(glance.taken(RULE, {})["r"], {"gist": "", "area": "", "facts": [], "who": [], "heads": {"content.1": "", "content.2": ""}})


class HealthTest(unittest.TestCase):
    def test_words_left_behind_by_a_change_are_reported_after_three_days(self):
        old = {**RULE, "status": "2027년 1월 1일부터 판매합니다."}
        self.assertEqual(glance.behind([RULE], {"r": stored()}), [])
        self.assertEqual(glance.behind([RULE], {"r": stored(rule=old, asOf="2026-12-20")}), [(RULE, "2026-12-20")])   # 넣은 날에 다시 고친 것도 알아낸다
        self.assertEqual(glance.behind([{**RULE, "changedOn": ""}], {"r": stored(rule=old)})[0][1], "2026-12-25")
        with mock.patch.object(rules_health.glance, "load", return_value={"r": stored(rule=old, asOf="2026-12-10")}), mock.patch.object(rules_health.glance, "problems", return_value=[]):
            self.assertEqual(rules_health.glance_problems([RULE], "2026-12-22"), [])
            self.assertEqual(rules_health.glance_problems([RULE], "2026-12-23"), ["규제를 한눈에 보는 글 1건이 규제가 바뀐 뒤 3일 넘게 그대로임(가 규정)"])
        with mock.patch.object(rules_health.glance, "load", return_value={"r": stored()}), mock.patch.object(rules_health.glance, "problems", return_value=[("r content.1", "요지가 없음")]):
            self.assertEqual(rules_health.glance_problems([RULE], "2026-12-30"), ["규제를 한눈에 보는 글: 맞지 않거나 빠진 것 1건(r content.1: 요지가 없음)"])


class PublishedTest(unittest.TestCase):
    def test_every_entry_names_a_rule_and_has_the_right_shape(self):
        """실린 규제의 글은 날마다 바뀌므로 수치가 맞는지는 상태 점검이 보고, 여기에서는 꼴만 본다."""
        rules = {rule["id"] for rule in json.loads(pathlib.Path(regulations.SOURCE).read_text(encoding="utf-8"))["regulations"]}
        book = glance.load()
        self.assertEqual(set(book) - rules, set())
        for name, entry in book.items():
            with self.subTest(name):
                self.assertIn(entry["area"], glance.AREAS)
                self.assertTrue(entry["gist"] and entry["stage"] and entry["asOf"] and entry["basis"])
                self.assertTrue(glance.FACTS[0] <= len(entry["facts"]) <= glance.FACTS[1])


if __name__ == "__main__":
    unittest.main()
