"""해설서에 실린 그림(data/handbook.json의 figure): 그림은 그 절의 글을 한눈에 보이게 한 것이므로, 글에 없는 수나 날짜를 그림에만 적지 않는다.

그 절의 글 말고 다른 것에 기대는 그림은 둘뿐이다.
  overview.laws    규정의 구성도. 규정의 번호와 위임 조항은 글에 다 적지 않고, 받아 둔 원문(originals)의 첫머리에 댄다.
  uk.eu-compare    영국과 EU의 비교. 영국 칸은 영국 CBAM의 장에, EU 칸은 나머지 장들에 적힌 것이어야 한다.
"""
import pathlib
import re
import unittest

from tools.common.jsonio import read_json
from tools.publish import figures, handbook

NUMBER = re.compile(r"\d+(?:[.,]\d+)*")
AMOUNT = re.compile(r"\d+(?:[.,]\d+)*\s?(?:만 파운드|파운드|유로|톤|년|개월|월|일|%)")     # 수와 그 단위
ELSEWHERE = {"overview.laws", "uk.eu-compare"}
LAW_NAME = re.compile(r"\(EU\) \d{4}/\d+")
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")


def section_words(one):
    """절에 적힌 모든 글: 제목, 문단, 목록, 표, 식과 풀이, 용어 풀이, 단서."""
    table = one.get("table") or {}
    formula = one.get("formula") or {}
    pieces = [one["title"], *one["body"], *one.get("list", []), *table.get("head", []), *(cell for row in table.get("rows", []) for cell in row),
              formula.get("text", ""), *(word for pair in formula.get("parts", []) for word in pair),
              *(word for term in one.get("terms", []) for word in (term["ko"], term["text"])), one.get("caveat", "")]
    return " ".join(pieces)


def korean_articles(text):
    """'제20조(5a), (6)' → {('20', '5a'), ('20', '6')}. 조를 다시 적지 않은 항은 바로 앞의 조에 딸린다."""
    found, article = set(), None
    for number, paragraph in re.findall(r"제(\d+)조|\((\d+[a-z]?)\)", text):
        if number:
            article = number
        else:
            found.add((article, paragraph))
    return found


def enabling_articles(front):
    """규정의 첫머리에서 근거로 든 조항: 'and in particular Articles 5(8) and 17(10) thereof' → {('5', '8'), ('17', '10')}."""
    match = re.search(r"\(EU\) 2023/956.{0,200}?in particular Articles? (.{1,120}?) thereof", front)
    return set(re.findall(r"(\d+)\((\d+[a-z]?)\)", match.group(1))) if match else set()


class StoredFigures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.book = read_json(handbook.SOURCE, None)
        cls.sections = {f"{chapter['id']}.{one['id']}": one for chapter in cls.book["chapters"] for one in chapter["sections"]}
        cls.figures = {key: one["figure"] for key, one in cls.sections.items() if one.get("figure")}

    def text(self, key):
        return section_words(self.sections[key])


class FactsTest(StoredFigures):
    """그림에 적힌 수와 날짜가 그 절의 글에 있는지."""

    def test_the_book_has_figures_of_many_kinds(self):
        self.assertGreaterEqual(len(self.figures), 70)
        self.assertGreaterEqual(len({figure["kind"] for figure in self.figures.values()}), 15)
        for chapter in self.book["chapters"]:
            drawn = [one["id"] for one in chapter["sections"] if one.get("figure")]
            self.assertGreaterEqual(len(drawn), 2, chapter["id"])   # 그림이 없는 장은 없다

    def test_a_figure_shows_no_number_the_section_does_not_state(self):
        for key, figure in self.figures.items():
            if key in ELSEWHERE:
                continue
            stated = set(NUMBER.findall(self.text(key)))
            # CBAM 계수의 그림은 적용하지 않는 해를 0으로 그렸다고 밝힌다(그 말의 0은 그림을 두고 한 말이다)
            allowed = {"0"} if figure["kind"] == "factor" else set()
            for text in figures.texts(figure):
                for number in NUMBER.findall(text):
                    self.assertIn(number, stated | allowed, f"{key}: {text}")

    def test_the_values_drawn_are_the_values_stated(self):
        # 막대와 계단으로만 그리는 값(글이 아니라 수로 적은 것)도 그 절에 있는 값이다
        seen = 0
        for key, figure in self.figures.items():
            stated = {float(number.replace(",", "")) for number in NUMBER.findall(self.text(key))}
            values = [step.get("value", step.get("total")) for step in figure.get("steps", []) if figure["kind"] == "waterfall"]
            values += [value for series in figure.get("series", []) for value in series["values"]]
            for value in values:
                self.assertIn(abs(value), stated, key)
                seen += 1
        self.assertGreaterEqual(seen, 12)

    def test_the_dates_of_a_timeline_are_stated_in_the_section(self):
        seen = 0
        for key, figure in self.figures.items():
            text = self.text(key)
            for mark in (mark for band in figure.get("bands", []) for mark in band["marks"]):
                if mark.get("date"):
                    year, month, day = (int(part) for part in mark["date"].split("-"))
                    self.assertIn(f"{year}년 {month}월 {day}일{mark.get('edge', '')}", text, f"{key}: {mark['label']}")
                else:
                    self.assertIn(mark["when"], text, f"{key}: {mark['label']}")
                seen += 1
        self.assertGreaterEqual(seen, 30)

    def test_the_coming_dates_of_a_timeline_are_known_elsewhere(self):
        # 앞으로 올 날짜(2027년부터)는 일정 화면의 의무이거나, 집행위원회가 질의응답에 적은 인증서 가격의 공개일이다
        duties = {duty["date"] for duty in read_json("data/duties.json", {})["duties"]}
        announced = self.price_dates()
        for key, figure in self.figures.items():
            for mark in (mark for band in figure.get("bands", []) for mark in band["marks"]):
                if mark.get("date", "") >= "2027-01-01":
                    self.assertIn(mark["date"], duties | set(announced), f"{key}: {mark['label']}")

    @staticmethod
    def price_dates():
        """받아 둔 질의응답 3.5에 적힌 2026년 분기 가격의 공개일 네 개."""
        text = handbook.corpus_texts()["qa"]["sec-3-5"]
        dates = re.findall(rf"(\d{{1,2}}) ({'|'.join(MONTHS)}) (\d{{4}})", text)
        return [f"{year}-{MONTHS.index(month) + 1:02d}-{int(day):02d}" for day, month, year in dates]

    def test_the_price_dates_are_the_ones_the_commission_announced(self):
        announced = self.price_dates()
        self.assertEqual(len(announced), 4)
        marks = self.figures["price.publish"]["bands"][0]["marks"]
        self.assertEqual([mark["date"] for mark in marks], announced)
        self.assertEqual([mark["label"] for mark in marks], [f"{at}분기 가격" for at in (1, 2, 3, 4)])
        rows = self.sections["price.publish"]["table"]["rows"][:4]
        for (name, when), date, at in zip(rows, announced, (1, 2, 3, 4)):
            year, month, day = (int(part) for part in date.split("-"))
            self.assertEqual((name, when), (f"2026년 {at}분기 가격", f"{year}년 {month}월 {day}일"))

    def test_the_dates_on_the_ring_of_the_year_are_stated(self):
        quarters = ["03-31", "06-30", "09-30", "12-31"]
        for key, figure in self.figures.items():
            if figure["kind"] != "ring":
                continue
            text = self.text(key)
            for mark in figure["marks"]:
                if mark.get("when"):   # 날짜 대신 말로 적은 것은 분기 말뿐이다
                    self.assertEqual((mark["when"], mark["dates"]), ("각 분기 말", quarters), key)
                    self.assertRegex(text, "분기 ?말", key)
                    continue
                for date in mark["dates"]:
                    month, day = (int(part) for part in date.split("-"))
                    self.assertIn(f"{month}월 {day}일", text, f"{key}: {mark['title']}")


class LawTreeTest(StoredFigures):
    """'CBAM 규정과 세부 규정' 그림: 규정의 번호와 위임 조항이 받아 둔 원문의 첫머리와 같은지."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.tree = cls.figures["overview.laws"]
        cls.leaves = [leaf for branch in cls.tree["branches"] for leaf in branch["items"]]
        cls.fronts = {name: parts.get("front", "") for name, parts in handbook.corpus_texts().items()}

    def test_the_number_on_a_leaf_is_the_law_it_opens(self):
        for leaf in self.leaves:
            name = leaf["href"].removeprefix("#law-")
            self.assertTrue(self.fronts.get(name), leaf["title"])
            celex = re.fullmatch(r"3(\d{4})R0*(\d+)", name)
            if celex:
                self.assertIn(f"(EU) {celex.group(1)}/{celex.group(2)}", leaf["text"].split(",")[0], leaf["title"])
            else:   # 번호를 아직 받지 못한 초안과 채택본
                self.assertEqual(LAW_NAME.findall(leaf["text"]), [], leaf["title"])

    def test_the_articles_on_a_leaf_are_the_ones_the_law_cites(self):
        for leaf in self.leaves:
            name = leaf["href"].removeprefix("#law-")
            earlier = pathlib.Path(f"collected/archive/pages/eu-earlier/{name}.txt")   # 통합본에는 근거 조항을 밝힌 첫머리가 없다. 처음 관보에 실린 글에서 읽는다
            articles = enabling_articles(self.fronts[name]) or enabling_articles(earlier.read_text(encoding="utf-8") if earlier.is_file() else "")
            self.assertTrue(articles, leaf["title"])
            self.assertEqual(korean_articles(leaf["tag"]), articles, leaf["title"])

    def test_the_amending_and_correcting_laws_name_the_law_they_change(self):
        self.assertIn("amending Regulation (EU) 2023/956", self.fronts["32025R2083"])
        self.assertIn("2025년 (EU) 2025/2083으로 개정", self.tree["root"]["text"])
        self.assertIn("(EU) 2025/2621, 정정 (EU) 2026/1740, 개정 (EU) 2026/2865", [leaf["text"] for leaf in self.leaves])
        self.assertIn("correcting Implementing Regulation (EU) 2025/2621", self.fronts["32026R1740"])
        self.assertIn("amending Implementing Regulation (EU) 2025/2621", self.fronts["32026R2865"])
        self.assertIn("신고인 지위와 등록부의 이행규정은 각각 (EU) 2025/2549와 (EU) 2025/2550으로", self.tree["note"])
        self.assertIn("amending and correcting Implementing Regulation (EU) 2025/486", self.fronts["32025R2549"])
        self.assertIn("amending and correcting Implementing Regulation (EU) 2024/3210", self.fronts["32025R2550"])

    def test_every_law_named_in_the_tree_is_one_of_those_checked(self):
        named = {name for text in figures.texts(self.tree) for name in LAW_NAME.findall(text)}
        leaves = {name for leaf in self.leaves for name in LAW_NAME.findall(leaf["text"].split(",")[0])}
        self.assertEqual(named - leaves, {"(EU) 2023/956", "(EU) 2025/2083", "(EU) 2026/1740", "(EU) 2026/2865", "(EU) 2025/2549", "(EU) 2025/2550"})

    def test_the_articles_are_read_from_both_languages(self):
        self.assertEqual(korean_articles("제20조(5a), (6)"), {("20", "5a"), ("20", "6")})
        self.assertEqual(korean_articles("제5조(8), 제17조(10)"), {("5", "8"), ("17", "10")})
        front = "Having regard to Regulation (EU) 2023/956 of the Council 1 , and in particular Article 20(5a), third subparagraph, and Article 20(6) thereof,"
        self.assertEqual(enabling_articles(front), {("20", "5a"), ("20", "6")})
        self.assertEqual(enabling_articles("Having regard to Directive 2003/87/EC, and in particular Article 10a(1) thereof,"), set())


class CompareTest(StoredFigures):
    """영국과 EU를 나란히 놓은 그림: 칸마다 그 제도의 장에 적힌 수와 단위여야 한다."""

    def test_each_side_repeats_what_its_own_chapters_say(self):
        figure = self.figures["uk.eu-compare"]
        united, union = [], []
        for key in self.sections:
            if key != "uk.eu-compare":
                (united if key.startswith("uk.") else union).append(self.text(key))
        self.assertEqual([side["title"] for side in figure["sides"]], ["영국 CBAM", "EU CBAM"])
        seen = 0
        for at, words in enumerate((" ".join(united), " ".join(union))):
            cells = [figure["sides"][at].get("text", "")] + [row["cells"][at] for row in figure["rows"]]
            for cell in cells:
                for number in NUMBER.findall(cell):
                    self.assertIn(number, NUMBER.findall(words), cell)
                for amount in AMOUNT.findall(cell):
                    self.assertIn(amount, words, cell)
                    seen += 1
        self.assertGreaterEqual(seen, 15)


class SameValuesTest(StoredFigures):
    """그림의 값이 비용 추정, 품목 목록, 부문별 정보가 쓰는 값과 같은지."""

    def test_the_markup_bars_are_the_ones_the_estimate_uses(self):
        figure = self.figures["defaults.markup"]
        self.assertEqual((figure["kind"], figure["unit"], figure["groups"]), ("bars", "%", ["2026년", "2027년", "2028년부터"]))
        by_sector = {tuple(group["sectors"]): group["values"] for group in read_json("data/calc.json", {})["markups"]}
        heavy, light = figure["series"]
        self.assertEqual((heavy["name"], heavy["values"]), ("시멘트, 철강, 알루미늄, 수소", [by_sector[("cement", "steel", "aluminium", "hydrogen")][year] for year in ("2026", "2027", "2028")]))
        self.assertEqual((light["name"], light["values"]), ("비료", [by_sector[("fertilisers",)]["2026"]] * 3))

    def test_the_worked_example_with_default_values_is_the_estimate(self):
        figure = self.figures["certificates.example"]
        goods = read_json("data/calc-goods.json", {})
        choice = next(one for one in goods["goods"] if one["code"] == "72081000")["defaults"][0]
        terms = read_json("data/calc.json", {})
        total = goods["rows"][choice["row"]]["total"]
        markup = next(group for group in terms["markups"] if "steel" in group["sectors"])["values"]["2026"]
        factor = next(path for path in read_json("data/factor.json", {})["paths"] if path["key"] == "current")["values"]["2026"]
        cscf = terms["cscf"]["values"]["2026"]
        embedded = total * (1 + markup / 100)
        allocation = choice["benchmark"][0] * factor / 100 * cscf / 100
        first, second, last = figure["steps"]
        self.assertEqual(figure["unit"], "tCO2e/t")
        self.assertEqual((first["value"], first["text"]), (round(embedded, 3), f"{total:.3f} × (1 + {markup}%)"))
        self.assertEqual((second["value"], second["text"]), (-round(allocation, 3), f"{choice['benchmark'][0]:.3f} × {factor}% × {cscf}%"))
        self.assertEqual(last["total"], round(embedded - allocation, 3))

    def test_the_worked_example_with_actual_data_uses_the_factor_of_its_year(self):
        # 가이던스 5d의 예시 3(탄소강 나사와 너트): 벤치마크는 본문에, 계수와 보정계수는 비용 추정의 자료에 있다
        made, taken, last = self.figures["certificates.actual"]["steps"]
        factor = next(path for path in read_json("data/factor.json", {})["paths"] if path["key"] == "current")["values"]["2027"]
        cscf = read_json("data/calc.json", {})["cscf"]["values"]["2027"]
        benchmark = float(NUMBER.findall(taken["text"])[0])
        self.assertEqual(taken["text"], f"{benchmark:.3f} × {factor:.1f}% × {cscf}%")
        self.assertEqual(-taken["value"], round(benchmark * factor / 100 * cscf / 100, 3))
        self.assertEqual(last["total"], round(made["value"] + taken["value"], 3))
        before = self.figures["embedded.example"]["steps"]
        self.assertEqual(made["value"], before[-1]["total"])
        self.assertEqual(before[-1]["total"], round(before[0]["value"] + before[1]["value"], 3))

    def test_the_factor_figures_draw_a_stored_path(self):
        paths = {path["key"] for path in read_json("data/factor.json", {})["paths"]}
        drawn = {key: figure["path"] for key, figure in self.figures.items() if figure["kind"] in ("factor", "stairs")}
        self.assertEqual(drawn, {"certificates.factor": "current", "ahead.phase-out": "current"})
        self.assertLessEqual(set(drawn.values()), paths)

    def test_the_sector_tiles_are_the_six_sectors_of_the_site(self):
        sectors = read_json("sources/sectors.json", {})["sectors"]
        tiles = self.figures["overview.sectors"]["items"]
        self.assertEqual(len(tiles), 6)
        self.assertEqual({tile["href"]: tile["photo"] for tile in tiles}, {f"#sector-{sector['key']}": f"sector-{sector['key']}" for sector in sectors})

    def test_the_matrix_agrees_with_the_item_list_on_indirect_emissions(self):
        # 품목 목록(data/cn.json)이 '직접배출량만'이라고 적은 품목과 그림이 같아야 한다. 철강 부문에서는 소결광(2601 12 00)만 간접배출량도 포함한다
        figure = self.figures["scope.direct-only"]
        rows = {row["title"]: row for row in figure["rows"]}
        self.assertEqual(figure["cols"], ["직접배출량", "간접배출량"])
        names = {"cement": "시멘트", "fertilisers": "비료", "steel": "철강", "aluminium": "알루미늄", "chemicals": "수소", "electricity": "전력"}
        both, direct = {}, {}
        for good in read_json("data/cn.json", {})["current"]:
            (direct if good["directOnly"] else both).setdefault(good["sector"], []).append(good)
        self.assertEqual(set(both) | set(direct), set(names))
        for sector, name in names.items():
            self.assertEqual(rows[name]["cells"], [True, sector not in direct], name)
        mixed = [good for sector in set(both) & set(direct) for good in both[sector]]
        self.assertEqual([good["codes"] for good in mixed], [["26011200"]])
        self.assertEqual((rows["소결광"]["text"], rows["소결광"]["cells"]), ("2601 12 00", [True, True]))
        self.assertEqual(len(rows), len(names) + len(mixed))


if __name__ == "__main__":
    unittest.main()
