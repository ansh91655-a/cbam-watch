"""부문별 생산공정의 자료(data/routes.json, tools/publish/routes.py)와 대한민국 기본값의 분포(tools/publish/spread.py)."""
import copy
import re
import unittest

from tools.check import term_check
from tools.common.jsonio import read_json
from tools.publish import handbook, routes, spread


def ranges(text):
    """공정의 CN 코드 칸을 [(처음, 끝)]으로 읽는다: '7208~7217, 2523 10 00' → [('7208', '7217'), ('25231000', '25231000')]. 괄호 안(제외와 일부)은 읽지 않는다."""
    found = []
    for piece in re.sub(r"\([^)]*\)", "", text).split(","):
        ends = ["".join(re.findall(r"\d", end)) for end in piece.split("~")]
        if ends[0]:
            found.append((ends[0], ends[-1]))
    return found


def covered(code, spans):
    return any(low <= code[:len(low)] and code[:len(high)] <= high for low, high in spans)


def headings(good):
    """품목의 코드들. '72'처럼 류 전체이면 그 류의 호 가운데 통째로 빠지지 않은 것(제72류는 7201~7229)."""
    if good["codes"] != ["72"]:
        return good["codes"]
    left_out = {code for one in good["except"] for code in one["codes"]}
    return [heading for heading in (f"72{at:02d}" for at in range(1, 30)) if heading not in left_out]


class RoutesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.body = read_json(routes.SOURCE, None)
        cls.by_sector = {one["sector"]: one for one in cls.body["sectors"]}

    def test_the_stored_routes_have_no_problems(self):
        self.assertEqual(routes.problems(self.body, term_check.load()), [])
        self.assertEqual(len(self.by_sector), 6)
        for one in self.body["sectors"]:
            self.assertEqual(one["figure"]["kind"], "graph", one["sector"])

    def test_the_quotes_are_in_the_stored_law(self):
        texts = handbook.corpus_texts()
        squeeze = lambda text: re.sub(r"\s+", " ", text)
        seen = 0
        for where, refs in [("공통", self.body["commonBasis"])] + [(one["sector"], one["basis"]) for one in self.body["sectors"]]:
            for basis in refs:
                for phrase in basis["contains"]:
                    self.assertIn(squeeze(phrase), texts[basis["act"]][basis["part"]], where)
                    seen += 1
        self.assertGreaterEqual(seen, 30)

    def test_every_good_of_a_sector_belongs_to_a_process(self):
        # 부속서 I의 품목(data/cn.json)마다 그 부문의 공정 하나는 그 코드를 다뤄야 한다
        names = {"chemicals": "hydrogen"}
        goods = read_json("data/cn.json", {})["current"]
        self.assertGreaterEqual(len(goods), 40)
        for good in goods:
            sector = names.get(good["sector"], good["sector"])
            spans = [span for step in self.by_sector[sector]["steps"] for span in ranges(step["cn"])]
            for code in headings(good):
                # 일부 소호만 대상인 호(7202)는 그 소호를 다루는 공정이 있으면 된다
                self.assertTrue(covered(code, spans) or any(low.startswith(code) for low, _ in spans), f"{sector}: {code}")

    def test_wrong_routes_are_caught(self):
        body = copy.deepcopy(self.body)
        body["sectors"][0]["steps"][0]["count"] = "가" * 230
        body["sectors"][1]["figure"]["wires"][0]["to"] = "nowhere"
        body["sectors"].pop()
        found = [what for _, what in routes.problems(body)]
        self.assertTrue(any(what.startswith("count: ") and "글이 김" in what for what in found))
        self.assertTrue(any("wires 1의 from과 to" in what for what in found))
        self.assertTrue(any(what.startswith("여섯 부문이 하나씩 있어야 함") for what in found))

    def test_the_site_gets_no_quotes(self):
        shown = routes.public(self.body)
        self.assertEqual([one["sector"] for one in shown["sectors"]], [one["sector"] for one in self.body["sectors"]])
        for one in shown["sectors"]:
            self.assertTrue(one["common"] and one["commonBasis"] and one["basis"])
            self.assertTrue(all(set(basis) == {"act", "part", "label"} for basis in one["basis"]))

    def test_ranges_of_codes_are_read(self):
        self.assertEqual(ranges("7205, 7208~7217"), [("7205", "7205"), ("7208", "7217")])
        self.assertEqual(ranges("3102(3102 10 제외), 2834 21 00"), [("3102", "3102"), ("28342100", "28342100")])
        self.assertTrue(covered("72171010", [("7208", "7217")]))
        self.assertFalse(covered("72181000", [("7208", "7217")]))


class SpreadTest(unittest.TestCase):
    SECTORS = {"sectors": [{"key": "steel", "name": "철강"}, {"key": "hydrogen", "name": "수소"}]}
    GOODS = {"rows": [{"origin": "kr", "shown": "7201", "total": 1.9}, {"origin": "kr", "shown": "7208", "total": 2.1}, {"origin": "kr", "shown": "7219", "total": 3.0}, {"origin": "other", "shown": "7203", "total": 9.9},
                      {"origin": "kr", "shown": "7318", "total": 7.7}],
             "goods": [{"sector": "steel", "defaults": [{"row": 0}, {"row": 3}]}, {"sector": "steel", "defaults": [{"row": 1}]}, {"sector": "steel", "defaults": [{"row": 2}]}]}

    def test_values_are_gathered_by_sector_and_group(self):
        groups = {"groups": [{"sector": "steel", "name": "선철 등", "from": "7201", "to": "7205"}, {"sector": "steel", "name": "강", "from": "7206", "to": "7229"}]}
        body, problems = spread.build(self.GOODS, groups, self.SECTORS)
        self.assertEqual(problems, [])
        self.assertEqual(body["left"], 1)   # 대한민국 표에 값이 없어 '그 밖의 나라' 값을 쓰는 항목
        self.assertEqual([(row["level"], row["name"], row["values"], row["middle"]) for row in body["rows"]],
                         [("sector", "철강", [1.9, 2.1, 3.0], 2.1), ("group", "선철 등", [1.9], 1.9), ("group", "강", [2.1, 3.0], 2.55)])
        self.assertEqual(body["rows"][0]["href"], "#sector-steel.values")

    def test_a_group_that_no_longer_fits_the_table_is_reported(self):
        groups = {"groups": [{"sector": "steel", "name": "선철 등", "from": "7201", "to": "7205"}, {"sector": "steel", "name": "빈 묶음", "from": "7301", "to": "7326"}]}
        _, problems = spread.build(self.GOODS, groups, self.SECTORS)
        self.assertEqual(problems, ["기본값의 묶음이 빔: 빈 묶음", "묶음에 들지 않은 기본값: 7208", "묶음에 들지 않은 기본값: 7219"])

    def test_the_stored_values_all_find_a_place(self):
        body, problems = spread.load()
        self.assertEqual(problems, [])
        goods = read_json("data/calc-goods.json", {})
        used = {pair["row"] for good in goods["goods"] for pair in good["defaults"]}
        korean = sorted(goods["rows"][at]["total"] for at in used if goods["rows"][at]["origin"] == "kr")
        self.assertEqual(sorted(value for row in body["rows"] if row["level"] == "sector" for value in row["values"]), korean)
        self.assertEqual(body["left"], len(used) - len(korean))
        for row in body["rows"]:
            self.assertEqual(row["values"], sorted(row["values"]))
            self.assertTrue(row["values"][0] <= row["middle"] <= row["values"][-1], row["name"])


if __name__ == "__main__":
    unittest.main()
