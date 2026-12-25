"""설명 그림(tools/publish/figures, site/js/figure)과 삽화(site/assets/art): 관계와 값의 그림이 꼴을 갖췄는지, 화면이 그릴 줄 아는 종류와 같은지,
다른 메뉴가 빌려 쓰는 해설서의 그림과 삽화가 실제로 있는지. 단순한 그림의 꼴은 tests/test_handbook.py, 해설서에 실린 그림의 사실은 tests/test_handbook_figures.py가 본다."""
import copy
import pathlib
import re
import unittest

from tools.art.iso import build
from tools.art.iso.scenes import SCENES
from tools.common.jsonio import read_json
from tools.publish import figures, handbook
from tools.publish.figures import charts, check, maps

SITE = pathlib.Path("site/js")
ART = pathlib.Path("site/assets/art")

SHAPES = {
    "graph": {"kind": "graph", "title": "제출할 인증서 수의 관계", "cols": 3, "frames": [{"id": "maker", "title": "생산자", "from": [0, 0], "to": [0, 1]}],
              "nodes": [{"id": "plant", "at": [0, 0], "art": "spot-plant", "title": "사업장", "text": "배출량을 측정"}, {"id": "report", "at": [0, 1], "title": "보고서"},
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
        self.assertTrue(any(what.startswith("nodes 1의 삽화가 없음") for what in changed("graph", nodes=[{**nodes[0], "art": "spot-nothing"}, *nodes[1:]])))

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

    def test_words_and_links_are_collected_from_every_depth(self):
        words = figures.texts(SHAPES["graph"])
        self.assertIn("산정한 값을 전달", words)
        self.assertIn("신고인이 내는 것", words)
        self.assertFalse({"plant", "spot-plant", "key", "#calc", "r"} & set(words))   # 이름표, 삽화, 뜻, 주소는 글이 아니다
        self.assertEqual(figures.hrefs(SHAPES["graph"]), ["#calc"])
        self.assertEqual(figures.hrefs(SHAPES["tree"]), ["#laws"])


class SiteTest(unittest.TestCase):
    """그림을 그리는 화면 모듈과 자료가 서로 맞는지."""

    @classmethod
    def setUpClass(cls):
        cls.scripts = {str(path.relative_to(SITE)): path.read_text(encoding="utf-8") for path in sorted(SITE.rglob("*.js"))}
        cls.book = read_json(handbook.SOURCE, None)
        cls.sections = {f"{chapter['id']}.{one['id']}": one for chapter in cls.book["chapters"] for one in chapter["sections"]}
        cls.pictures = {path.stem for path in ART.glob("*.svg")}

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

    def test_every_picture_named_in_the_scripts_is_drawn(self):
        named = {}
        for name, text in self.scripts.items():
            for picture in re.findall(r'["\'](spot-[a-z-]+)["\']', text) + re.findall(r'\bart: "([a-z-]+)" ?[,}]', text):
                named.setdefault(picture, name)
        self.assertGreaterEqual(len(named), 5)   # 메뉴와 단계의 삽화는 2026-12-25에 화면에서 뺐다
        self.assertEqual({picture: name for picture, name in named.items() if picture not in self.pictures}, {})

    def test_every_chapter_sector_and_institution_has_its_picture(self):
        wanted = {f"hb-{chapter['id']}" for chapter in self.book["chapters"]}
        wanted |= {f"sector-{sector['key']}" for sector in read_json("sources/sectors.json", {})["sectors"]}
        institutions = read_json("data/procedures.json", {})["institutions"]
        wanted |= {f"spot-{one['key']}" for one in institutions}
        wanted |= {row["art"] for row in self.book["numbers"]}
        self.assertEqual(wanted - self.pictures, set())
        self.assertEqual(len(institutions), 9)

    def test_the_pictures_carry_shapes_only(self):
        # 색은 css/art.css가 정한다(화면의 색 변형마다 다르다). 파일에는 색도, 글자도, 바깥 주소도 두지 않는다
        for path in ART.glob("*.svg"):
            text = path.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("<svg "), path.name)
            self.assertNotRegex(text, r"<(?:text|image|script|style|foreignObject)\b|#[0-9a-fA-F]{3,8}\b|\burl\(|href=", path.name)
            self.assertLess(len(text), 60000, path.name)

    def test_the_pictures_are_what_the_program_draws(self):
        # 파일을 손으로 고치거나 프로그램만 고치고 다시 그리지 않으면 여기에서 잡힌다: python3 -m tools.art.iso.build site/assets/art
        self.assertEqual(set(SCENES), self.pictures)
        for name in SCENES:
            self.assertTrue((ART / f"{name}.svg").read_text(encoding="utf-8") == build.text(name), name)

    def test_the_colors_of_every_shape_are_set(self):
        styled = set(re.findall(r"\.([a-z][a-z0-9]*)", re.sub(r"\{[^}]*\}", "{}", pathlib.Path("site/css/art.css").read_text(encoding="utf-8"))))
        used = {name for path in ART.glob("*.svg") for group in re.findall(r'class="([^"]+)"', path.read_text(encoding="utf-8")) for name in group.split()}
        self.assertEqual(used - styled - {"n"}, set())   # n(남색)은 함께 적힌 선의 클래스(hand, rim 등)가 색을 정한다

    def test_the_names_of_pictures_are_checked_against_the_folder(self):
        self.assertEqual(set(check.art_names()), self.pictures)


if __name__ == "__main__":
    unittest.main()
