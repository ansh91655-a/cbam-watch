"""규정 원문의 목록 화면에 보이는 문서의 구성(tools.laws.maps, data/lawmaps.json)."""
import unittest

from tools.common.jsonio import read_json
from tools.laws import corpus, maps
from tools.publish import figures

SOURCE = {"maps": [
    {"group": "act", "figure": {"kind": "tiles", "title": "그 밖의 법령", "items": [{"id": "act-2", "title": "둘째"}, {"id": "gone", "title": "없는 법령"}]}},
    {"group": "guide", "figure": {"kind": "tree", "title": "가이던스", "root": {"title": "가이던스"}, "branches": [
        {"title": "개요", "items": [{"id": "guide-1", "title": "첫째"}]}, {"title": "빈 묶음", "items": [{"id": "gone", "title": "없는 문서"}]},
        {"title": "부문별", "items": [{"title": "철강", "links": [{"id": "fact-1", "text": "생산자용"}, {"id": "gone", "text": "수입자용"}]}, {"title": "수소", "links": [{"id": "gone", "text": "생산자용"}]}]}]}}]}
HANDBOOK = {"chapters": [{"id": "overview", "sections": [{"id": "laws", "figure": {"kind": "tree", "root": {"title": "규정", "href": "#law-act-1"}, "branches": []}}]}]}


def listing(name, group):
    return {"id": name, "group": group, "name": f"{name}의 이름", "official": name.upper()}


LISTED = [listing("act-1", "act"), listing("act-2", "act"), listing("act-3", "act"), listing("guide-1", "guide"), listing("fact-1", "guide"), listing("guide-9", "guide")]


class Build(unittest.TestCase):
    def setUp(self):
        self.found = {one["group"]: one for one in maps.build(LISTED, SOURCE, HANDBOOK)["maps"]}

    def test_ids_become_links_and_missing_documents_are_left_out(self):
        self.assertEqual(self.found["act"]["figure"]["items"], [{"title": "둘째", "href": "#law-act-2"}])
        branches = self.found["guide"]["figure"]["branches"]
        self.assertEqual([branch["title"] for branch in branches], ["개요", "부문별"])
        self.assertEqual(branches[1]["items"], [{"title": "철강", "links": [{"text": "생산자용", "href": "#law-fact-1"}]}])

    def test_new_documents_are_not_lost(self):
        self.assertEqual([one["href"] for one in self.found["act"]["rest"]], ["#law-act-3"])        # act-1은 해설서의 그림에 있다
        self.assertEqual([one["href"] for one in self.found["guide"]["rest"]], ["#law-guide-9"])


class RealData(unittest.TestCase):
    def test_figures_keep_the_form(self):
        documents = [{"id": act["id"], "group": act.get("group", "act"), "name": act["name"], "official": act["name"]} for act in corpus.documents()]
        found = maps.build(documents)["maps"]
        self.assertEqual([one["group"] for one in found], ["act", "guide", "manual", "paper"])
        for one in found:
            with self.subTest(group=one["group"]):
                self.assertEqual(figures.problems(one["figure"]), [])

    def test_law_figure_is_still_in_the_handbook(self):
        self.assertTrue(maps.ids(maps.law_figure(read_json(maps.HANDBOOK, {}))))


if __name__ == "__main__":
    unittest.main()
