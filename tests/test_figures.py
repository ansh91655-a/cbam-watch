"""설명 그림(tools/publish/figures, site/js/figure): 관계와 값의 그림이 꼴을 갖췄는지, 화면이 그릴 줄 아는 종류와 같은지,
다른 메뉴가 빌려 쓰는 해설서의 그림과 칸에 놓는 실제 사진이 있는지. 단순한 그림의 꼴은 tests/test_handbook.py, 해설서에 실린 그림의 사실은 tests/test_handbook_figures.py가 본다."""
import copy
import pathlib
import re
import unittest

from tools.common.jsonio import read_json
from tools.publish import figures, handbook
from tools.publish.figures import shelf
from tools.publish.figures import charts, check, maps

SITE = pathlib.Path("site/js")

SHAPES = {
    "graph": {"kind": "graph", "title": "제출할 인증서 수의 관계", "cols": 3, "frames": [{"id": "maker", "title": "생산자", "from": [0, 0], "to": [0, 1]}],
              "nodes": [{"id": "plant", "at": [0, 0], "title": "사업장", "text": "배출량을 측정"}, {"id": "report", "at": [0, 1], "title": "보고서"},
                        {"id": "form", "at": [2, 0], "span": [1, 2], "tone": "key", "title": "신고서", "href": "#calc"}],
              "wires": [{"from": "plant", "to": "report", "word": "작성"}, {"from": "maker", "to": "form", "text": "산정한 값을 전달", "out": "r", "in": "l", "inAt": 0.3, "dash": True}],
              "keys": [{"tone": "key", "text": "신고인이 내는 것"}]},
    "tree": {"kind": "tree", "title": "규정의 구성", "root": {"title": "CBAM 규정", "href": "#laws"},
             "branches": [{"title": "산정", "items": [{"title": "산정 방법", "text": "이행규정", "tag": "제7조(7)"}]}, {"title": "검증", "items": [{"title": "검증 원칙"}]}]},
    "decide": {"kind": "decide", "title": "CBAM 적용 여부의 판단", "steps": [{"ask": "부속서 I의 제품인가", "out": "아니요", "end": {"title": "적용되지 않음", "tone": "stop"}}],
               "last": {"title": "CBAM 적용", "tone": "go"}},
    "compare": {"kind": "compare", "title": "두 값의 비교", "sides": [{"title": "실제 데이터"}, {"title": "기본값", "text": "집행위원회가 정함"}],
                "rows": [{"name": "검증", "cells": ["필요", "필요 없음"]}, {"name": "마크업", "cells": ["없음", "있음"]}]},
    "threshold": {"kind": "threshold", "title": "임계값의 앞과 뒤", "mark": {"value": "50톤", "text": "수입자별 순중량"},
                  "below": {"title": "넘지 않으면", "items": ["의무를 면제"]}, "above": {"title": "넘으면", "items": ["의무를 적용"]}, "except": {"title": "전력과 수소"}},
    "ring": {"kind": "ring", "title": "매년 반복되는 기한", "center": {"title": "매년"},
             "marks": [{"dates": ["09-30"], "edge": "까지", "title": "신고서 제출", "tone": "key"}, {"dates": ["03-31", "06-30"], "when": "분기 말", "title": "인증서 보유"}]},
    "code": {"kind": "code", "title": "코드의 자리", "parts": [{"digits": "72", "name": "류"}, {"digits": "08", "name": "호", "text": "앞의 네 자리"}]},
    "waterfall": {"kind": "waterfall", "title": "인증서 수의 계산", "unit": "tCO2e/t", "steps": [{"label": "내재배출량", "value": 2.33}, {"label": "무상할당량", "value": -1.336}, {"label": "제출할 인증서", "total": 0.994}]},
    "stairs": {"kind": "stairs", "title": "해마다의 몫", "path": "current", "free": "무상할당", "pay": "인증서"},
    "spread": {"kind": "spread", "title": "기본값의 분포", "origin": "kr", "sector": "steel"},
}


def changed(name, **parts):
    return figures.problems({**copy.deepcopy(SHAPES[name]), **parts})


class ShapeTest(unittest.TestCase):
    def test_every_kind_has_a_shape_that_passes(self):
        self.assertEqual(set(SHAPES), set(maps.CHECKS) | set(charts.CHECKS))
        for kind, figure in SHAPES.items():
            self.assertEqual(figures.problems(figure), [], kind)

    def test_nodes_and_wires_of_a_graph_fit_together(self):
        nodes = SHAPES["graph"]["nodes"]
        self.assertIn("cols는 2~5여야 함", changed("graph", cols=6))
        self.assertIn("nodes 2의 자리가 다른 칸과 겹침", changed("graph", nodes=[nodes[0], {**nodes[1], "at": [0, 0]}, nodes[2]]))
        self.assertIn("nodes 2의 at은 [칸, 줄]이고 칸은 cols보다 작아야 함", changed("graph", nodes=[nodes[0], {**nodes[1], "at": [3, 0]}, nodes[2]]))
        self.assertIn("nodes 2의 id가 없거나 겹침", changed("graph", nodes=[nodes[0], {**nodes[1], "id": "plant"}, nodes[2]]))
        self.assertIn("wires 1의 from과 to는 서로 다른 nodes(또는 frames)의 id여야 함", changed("graph", wires=[{"from": "plant", "to": "nowhere"}]))
        self.assertIn("wires 1의 from과 to는 서로 다른 nodes(또는 frames)의 id여야 함", changed("graph", wires=[{"from": "plant", "to": "plant"}]))
        self.assertIn("wires 1의 out과 in은 l, r, t, b 가운데 하나여야 함", changed("graph", wires=[{"from": "plant", "to": "form", "out": "up"}]))
        self.assertTrue(any(what.startswith("wires 1의 word이 너무 김") for what in changed("graph", wires=[{"from": "plant", "to": "form", "word": "선 위에 길게 적은 말"}])))
        self.assertTrue(any("tone은" in what for what in changed("graph", nodes=[{**nodes[0], "tone": "blue"}, *nodes[1:]])))

    def test_the_parts_of_the_other_maps_fit_together(self):
        self.assertIn("branches은 2~5개여야 함", changed("tree", branches=SHAPES["tree"]["branches"][:1]))
        self.assertIn("steps 1의 out은 '예'나 '아니요'여야 함", changed("decide", steps=[{**SHAPES["decide"]["steps"][0], "out": "글쎄"}]))
        self.assertIn("last이 없음", changed("decide", last=None))
        self.assertIn("rows 1의 cells는 sides와 같은 수여야 함", changed("compare", rows=[{"name": "검증", "cells": ["필요"]}, SHAPES["compare"]["rows"][1]]))
        self.assertIn("above가 없음", changed("threshold", above=None))
        self.assertIn("marks 1의 dates는 09-30 꼴의 목록이어야 함", changed("ring", marks=[{"dates": ["9월 30일"], "title": "신고서 제출"}, SHAPES["ring"]["marks"][1]]))
        self.assertIn("parts 1의 digits는 숫자여야 함", changed("code", parts=[{"digits": "ex72", "name": "류"}, SHAPES["code"]["parts"][1]]))

    def test_the_sums_and_names_of_the_charts_hold(self):
        steps = SHAPES["waterfall"]["steps"]
        self.assertIn("steps 3의 total이 앞의 합과 다름(0.9, 0.994)", changed("waterfall", steps=[*steps[:2], {"label": "제출할 인증서", "total": 0.9}]))
        self.assertIn("total이 하나도 없음", changed("waterfall", steps=steps[:2]))
        self.assertIn("steps 1에는 value와 total 가운데 하나만 수로 적음", changed("waterfall", steps=[{"label": "내재배출량", "value": 1, "total": 1}, *steps[1:]]))
        self.assertIn("steps 2까지의 합이 0보다 작음", changed("waterfall", steps=[{"label": "가", "value": 1}, {"label": "나", "value": -2}, {"label": "다", "total": -1}]))
        self.assertIn("path에 data/factor.json의 경로 이름을 적음", changed("stairs", path="2026"))
        self.assertIn("origin에 data/spread.json의 원산지를 적음", changed("spread", origin="대한민국"))

    def test_names_the_screen_does_not_draw_are_reported(self):
        # 예전의 삽화(art)와 화살표의 말(links)처럼 이제 그리지 않는 것을 적으면 말없이 사라진다
        steps = [{"title": "통지"}, {"title": "등록"}]
        self.assertEqual(figures.problems({"kind": "flow", "title": "흐름", "steps": steps}), [])
        self.assertEqual(figures.problems({"kind": "flow", "title": "흐름", "steps": [{**steps[0], "art": "spot-x"}, steps[1]], "links": ["보낸다"]}), ["쓰지 않는 이름이 있음: art, links"])
        self.assertEqual(set(figures.PARTS), set(figures.KINDS))

    def test_words_and_links_are_collected_from_every_depth(self):
        words = figures.texts(SHAPES["graph"])
        self.assertIn("산정한 값을 전달", words)
        self.assertIn("신고인이 내는 것", words)
        self.assertFalse({"plant", "key", "#calc", "r"} & set(words))   # 이름표, 뜻, 주소는 글이 아니다
        self.assertEqual(figures.hrefs(SHAPES["graph"]), ["#calc"])
        self.assertEqual(figures.hrefs(SHAPES["tree"]), ["#laws"])


class SiteTest(unittest.TestCase):
    """그림을 그리는 화면 모듈과 자료가 서로 맞는지."""

    @classmethod
    def setUpClass(cls):
        cls.scripts = {str(path.relative_to(SITE)): path.read_text(encoding="utf-8") for path in sorted(SITE.rglob("*.js"))}
        cls.book = read_json(handbook.SOURCE, None)
        cls.sections = {f"{chapter['id']}.{one['id']}": one for chapter in cls.book["chapters"] for one in chapter["sections"]}

    def test_the_site_draws_the_kinds_the_check_knows(self):
        listed = re.search(r"const DRAW = \{([^}]+)\}", self.scripts["figure/figure.js"]).group(1)
        self.assertEqual({name.strip() for name in listed.split(",")}, set(figures.KINDS))
        for kind in figures.KINDS:
            self.assertIn(f"export function {kind}(figure", self.scripts[f"figure/kinds/{kind}.js"], kind)

    def test_the_figures_other_menus_borrow_are_in_the_handbook(self):
        # 다른 메뉴는 해설서의 그림을 "장.절"로 부른다(figure/book.js). 절의 이름을 바꾸거나 그림을 빼면 그 메뉴의 그림이 말없이 사라지므로 여기에서 잡는다
        chapters = "|".join(chapter["id"] for chapter in self.book["chapters"])
        borrowed = {}
        for name, text in self.scripts.items():
            if "bookFigure(" in text or "figureSection(" in text:
                for ref in re.findall(rf'"((?:{chapters})\.[a-z0-9-]+)"', text):
                    borrowed.setdefault(ref, []).append(name)
        self.assertGreaterEqual(len(borrowed), 11)
        for ref, names in borrowed.items():
            self.assertTrue((self.sections.get(ref) or {}).get("figure"), f"{ref}: {names}")

    def test_the_menus_get_only_the_figures(self):
        """다른 메뉴는 그림만 모은 파일을 받는다. 그림이 뒤늦게 끼어들어 아래 글을 밀지 않도록, 그 메뉴는 그리기 전에 그 파일을 기다린다."""
        found = shelf.shelf({"chapters": [{"id": "a", "sections": [{"id": "b", "figure": {"kind": "flow"}, "body": ["글"]}, {"id": "c", "body": ["글"]}]}]})
        self.assertEqual(found, {"a.b": {"kind": "flow"}})
        self.assertEqual(shelf.shelf({}), {})
        views = pathlib.Path("site/js/views")
        drawn_by = {"laws/documents.js": "laws.js", "handbook/contents.js": "handbook.js", "rules/detail.js": "rules.js"}   # 부품이 그림을 놓으면 그것을 부르는 화면이 기다린다
        users = [path.relative_to(views).as_posix() for path in views.rglob("*.js") if re.search(r"\b(?:bookFigure|figureSection)\(", path.read_text(encoding="utf-8"))]
        self.assertGreater(len(users), 8)
        for name in users:
            with self.subTest(name):
                self.assertIn("data.figures()", (views / drawn_by.get(name, name)).read_text(encoding="utf-8"))

    def test_every_chapter_sector_and_document_has_its_photo(self):
        # 화면 머리 띠와 해설서의 칸은 이름으로 사진을 부른다(photo/where.js). 장이나 부문을 더하고 사진을 정하지 않으면 그 자리가 비므로 여기에서 잡는다
        names = check.photo_names()
        wanted = {f"hb-{chapter['id']}" for chapter in self.book["chapters"]} | {f"sector-{sector['key']}" for sector in read_json("sources/sectors.json", {})["sectors"]}
        self.assertEqual(wanted - names, set())
        self.assertIn("laws", names)   # 한 부문만 다루지 않는 문서(photo/laws.js)
        for sector in re.findall(r'"guide-5[a-f]": "([a-z]+)"', self.scripts["photo/laws.js"]):
            self.assertIn(f"sector-{sector}", names)

    def test_the_sectors_in_figures_carry_real_photos(self):
        # 여섯 부문은 실제 사진으로 보인다. 다른 칸에는 사진을 두지 않는다
        for ref in ("overview.sectors", "uk.goods"):
            items = self.sections[ref]["figure"]["items"]
            self.assertTrue(all(one["photo"].startswith("sector-") for one in items), ref)
        others = [(ref, one["photo"]) for ref, section in self.sections.items() if ref not in ("overview.sectors", "uk.goods")
                  for one in (section.get("figure") or {}).get("items", []) if isinstance(one, dict) and one.get("photo")]
        self.assertEqual(others, [])

    def test_a_photo_that_is_not_there_is_reported(self):
        items = [{"photo": "sector-nothing", "title": "철강"}, {"title": "비료"}]
        self.assertIn("items 1의 사진이 없음: 'sector-nothing'(site/js/photo/where.js)", figures.problems({"kind": "tiles", "title": "부문", "items": items}))


if __name__ == "__main__":
    unittest.main()
