"""영국 정부 문서에서 기본값, 요율, 환율을 읽는 일(tools/ukcalc)과 사이트에 싣는 꼴(tools/publish/ukcalc.py)."""
import copy
import datetime
import pathlib
import tempfile
import unittest

from tools.common.jsonio import read_json
from tools.publish import evidence, ukcalc
from tools.run import reference_health
from tools.ukcalc import KEYS, Unreadable, defaults, exchange, pages, rates, run, scope

HEAD = "<tr><th>Combined Nomenclature (CN) code</th><th>Combined Nomenclature (CN) description</th><th>Default value (tonnes of carbon dioxide equivalent (tCO2e) per tonne of product)</th></tr>"
GOODS = {
    "Aluminium": [("76011010", "Aluminium slabs", "2.058")], "Cement": [("25232900", "Portland cement", "1.375")], "Fertilisers": [("31021019", "Urea", "1.392")],
    "Hydrogen": [("28041000", "Hydrogen", "28.378")], "Iron and steel": [("72081000", "Flat-rolled", "2.722"), ("73181510", "Screws", "3.1")],
}
RATES = ["How and when rates apply", "iron and steel", "Current CBAM rates", "The Quarter 1 2027 (1 January to 31 March 2027) CBAM rate (tCO2e) for each sector is as follows:",
         "Iron and steel — £10.33", "Aluminium — £10.43", "Cement — £9.36", "Fertiliser — £1.55", "Hydrogen — £9.85", "These rates will be updated on a quarterly basis."]
MONEY = """<p>Use these exchange rates for any Carbon Price Relief being claimed on Carbon Border Adjustment Mechanism (CBAM) goods imported in Quarter 1 2027 (1 January 2027 to 31 March 2027).</p>
<table><tr><th>Country or Territory</th><th>Currency</th><th>Currency code</th><th>Average currency units per £1</th></tr>
<tr><td>Eurozone</td><td>Euro</td><td>EUR</td><td>1.1866</td></tr><tr><td>South Korea</td><td>Won</td><td>KRW</td><td>1,790.0063</td></tr></table>"""


def table(rows):
    return "<table>" + HEAD + "".join(f"<tr><td>{code}</td><td>{text}</td><td>{value} tCO2e per tonne</td></tr>" for code, text, value in rows) + "</table>"


class Shelf(unittest.TestCase):
    """임시 폴더에 문서를 놓고 받아 둔 문서처럼 읽는다"""

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)

    def page(self, name, title, html, updated="2026-12-18T11:00:00+00:00"):
        path = pathlib.Path(self.folder.name) / f"{name}.html"
        path.write_text(f"<html><body>{html}</body></html>", encoding="utf-8")
        return {"name": name, "url": f"https://www.gov.uk/{name}", "title": title, "updated": updated, "htmlPath": str(path)}

    def book(self, goods=None, law=None):
        goods = goods or GOODS
        rows = [self.page(f"defaults-{name.lower().replace(' ', '-')}", f"{name} default values", table(listed), "2026-11-19T00:00:00+00:00") for name, listed in goods.items()]
        rows.append(self.page("notice-the-carbon-border-adjustment-mechanism-default-values-force-of-law-notice-draft", "Notice", "".join(table(listed) for listed in (law or goods).values())))
        rows.append(self.page("rates", "Rates", "".join(f"<p>{line}</p>" for line in RATES), "2026-12-17T12:00:00+00:00"))
        rows.append(self.page("exchange-quarter-1", "Quarter 4 (1 October 2026 to 31 December 2026) — Carbon Price Relief currency exchange rates", MONEY, "2026-12-22T07:00:00+00:00"))
        return {row["name"]: row for row in rows}


class ReadTest(Shelf):
    def test_default_values_are_read_with_their_sector_and_compared_with_the_notice(self):
        goods, day = defaults.read(self.book())
        self.assertEqual(goods["72081000"], {"text": "Flat-rolled", "sector": "steel", "value": 2.722})
        self.assertEqual({good["sector"] for good in goods.values()}, set(KEYS))
        self.assertEqual(day, "2026-12-18")

    def test_a_value_that_differs_from_the_notice_is_not_used(self):
        law = copy.deepcopy(GOODS)
        law["Cement"] = [("25232900", "Portland cement", "1.4")]
        with self.assertRaisesRegex(Unreadable, "기본값이 다른 품목 1개.*25232900"):
            defaults.read(self.book(law=law))

    def test_a_changed_table_stops_the_reading(self):
        for spoiled in ({**GOODS, "Cement": [("2523", "Cement", "1.375")]}, {**GOODS, "Cement": [("25232900", "Cement", "see below")]}, {key: value for key, value in GOODS.items() if key != "Hydrogen"}):
            with self.assertRaises(Unreadable):
                defaults.read(self.book(goods=spoiled))

    def test_the_exchange_rate_belongs_to_the_quarter_of_import(self):
        found, bad = exchange.read(self.book())
        self.assertEqual(bad, [])
        self.assertEqual(found, [{"period": "2027-Q1", "from": "2027-01-01", "to": "2027-03-31", "average": "2026-Q4", "won": 1790.0063, "euro": 1.1866, "updated": "2026-12-22"}])
        odd = self.page("exchange-odd", "Quarter 4 (1 October 2026 to 31 December 2026)", MONEY.replace("1,790.0063", "17.9"))
        self.assertIn("won 환율을 읽지 못함", exchange.read({"exchange-odd": odd})[1][0])


class RatesTest(unittest.TestCase):
    def test_the_list_after_the_quarter_is_read(self):
        found, bad = rates.read(RATES)
        self.assertEqual(bad, [])
        self.assertEqual(found, [{"period": "2027-Q1", "from": "2027-01-01", "to": "2027-03-31", "rates": {"steel": 10.33, "aluminium": 10.43, "cement": 9.36, "fertilisers": 1.55, "hydrogen": 9.85}}])

    def test_two_quarters_on_one_page_do_not_mix(self):
        second = [line.replace("Quarter 1 2027 (1 January to 31 March 2027)", "Quarter 2 2027 (1 April to 30 June 2027)").replace("£10.33", "£11.02") for line in RATES]
        found, bad = rates.read(second + RATES)
        self.assertEqual([(row["period"], row["rates"]["steel"]) for row in found], [("2027-Q1", 10.33), ("2027-Q2", 11.02)])

    def test_a_table_is_read_too(self):
        rows = [["Sector", "CBAM rate"], ["Iron and steel", "£10.33"], ["Aluminium", "£10.43"], ["Cement", "£9.36"], ["Fertiliser", "£1.55"], ["Hydrogen", "£9.85"]]
        found, bad = rates.read(["The Quarter 3 2027 (1 July to 30 September 2027) CBAM rates are as follows:"], [{"head": rows[0], "rows": rows}])
        self.assertEqual((found[0]["period"], found[0]["rates"]["fertilisers"], bad), ("2027-Q3", 1.55, []))

    def test_a_missing_sector_is_told_and_not_published(self):
        found, bad = rates.read([line for line in RATES if not line.startswith("Hydrogen")])
        self.assertEqual(found, [])
        self.assertEqual(bad, ["2027-Q1: 빠진 부문 hydrogen"])
        self.assertEqual(rates.read(["nothing here"])[1], ["분기와 부문별 금액을 하나도 읽지 못함"])

    def test_the_ways_a_quarter_is_written(self):
        for text, period in (("Quarter 1 2027 (1 January to 31 March 2027)", "2027-Q1"), ("Quarter 4 (1 October 2026 to 31 December 2026) — rates", "2026-Q4"), ("Q2 2028", "2028-Q2"), ("in February 2028", None)):
            self.assertEqual((rates.quarter_in(text) or {}).get("period"), period)


class ScopeTest(unittest.TestCase):
    def test_schedule_16_is_read_with_its_exceptions(self):
        book = scope.read()
        self.assertEqual(set(book), set(KEYS))
        self.assertIn("720221", book["steel"]["out"])
        self.assertIn("310560", book["fertilisers"]["out"])

    def test_a_code_outside_the_schedule_is_found(self):
        book = {"cement": {"in": ["2523"], "out": []}, "fertilisers": {"in": ["3105"], "out": ["310560"]}, "steel": {"in": ["72"], "out": []}, "aluminium": {"in": ["7601"], "out": []}, "hydrogen": {"in": ["280410"], "out": []}}
        goods = {"25232900": {"sector": "cement"}, "31056000": {"sector": "fertilisers"}, "72081000": {"sector": "steel"}, "28041000": {"sector": "hydrogen"}}
        found = scope.problems(goods, book)
        self.assertEqual(found, ["부칙 16의 fertilisers 품목이 아님: 31056000", "부칙 16의 aluminium 품목인데 기본값이 없음: 7601"])


class MergeTest(unittest.TestCase):
    OLD = [{"period": "2027-Q1", "rates": {"steel": 10.33}, "published": "2026-12-17", "firstSeen": "2026-12-23"}]

    def test_an_old_quarter_stays_when_the_page_shows_only_the_new_one(self):
        rows, added, revised = run.fold(self.OLD, [{"period": "2027-Q2", "rates": {"steel": 11}, "published": "2027-04-01"}], "rates", ("rates",), "2027-04-02")
        self.assertEqual([row["period"] for row in rows], ["2027-Q1", "2027-Q2"])
        self.assertEqual((added, revised, rows[1]["firstSeen"]), (["2027-Q2"], [], "2027-04-02"))

    def test_the_same_value_keeps_the_first_day_and_a_changed_one_is_recorded(self):
        same, added, revised = run.fold(self.OLD, [{"period": "2027-Q1", "rates": {"steel": 10.33}, "published": "2027-01-05"}], "rates", ("rates",), "2027-01-06")
        self.assertEqual((same, added, revised), (self.OLD, [], []))
        rows, _, revised = run.fold(self.OLD, [{"period": "2027-Q1", "rates": {"steel": 10.4}, "published": "2027-01-05"}], "rates", ("rates",), "2027-01-06")
        self.assertEqual((rows[0]["rates"], rows[0]["firstSeen"]), ({"steel": 10.4}, "2026-12-23"))
        self.assertEqual(revised, [{"what": "rates", "period": "2027-Q1", "was": {"rates": {"steel": 10.33}}, "now": {"rates": {"steel": 10.4}}, "at": "2027-01-06"}])


class StoredTest(unittest.TestCase):
    """저장소의 자료"""

    @classmethod
    def setUpClass(cls):
        cls.terms, cls.values = read_json(ukcalc.SOURCE), read_json(ukcalc.VALUES)

    def test_the_stored_data_has_no_problem_and_matches_the_stored_pages(self):
        self.assertEqual(ukcalc.blocking(ukcalc.problems(self.terms, self.values)), [])
        body, told = run.build(pages.load(), self.values, "2026-12-23")
        self.assertEqual((body["goods"], told["revised"]), (self.values["goods"], []))

    def test_the_file_is_written_one_row_to_a_line_and_reads_back(self):
        import json
        text = run.dump(self.values)
        self.assertEqual(json.loads(text), self.values)
        self.assertGreater(text.count("\n"), len(self.values["goods"]))

    def test_the_site_gets_names_but_not_the_evidence(self):
        body = ukcalc.public(self.terms, self.values)
        self.assertEqual(body["quarters"][0]["label"], "2027년 1분기")
        self.assertEqual((body["exchange"][0]["label"], body["exchange"][0]["average"]), ("2027년 1분기", "2026년 4분기"))
        self.assertTrue(body["pages"]["rates"].startswith("https://www.gov.uk/"))
        self.assertNotIn("evidence", str(body))
        self.assertNotIn("collected/", str(body))

    def test_broken_values_stop_the_site(self):
        for spoil in (lambda v: v["goods"].append(["7208", "x", "steel", 1]), lambda v: v["quarters"][0]["rates"].pop("steel"), lambda v: v.update(quarters=[]), lambda v: v["exchange"][0].update(won=0)):
            values = copy.deepcopy(self.values)
            spoil(values)
            self.assertTrue(ukcalc.blocking(ukcalc.problems(self.terms, values)))
        self.assertTrue(ukcalc.blocking(ukcalc.problems(None, self.values)))

    def test_a_vanished_sentence_is_told_but_does_not_stop_the_site(self):
        terms = copy.deepcopy(self.terms)
        terms["notes"][0]["evidence"] = {"page": "rates", "contains": ["no such sentence"]}
        found = ukcalc.problems(terms, self.values)
        self.assertEqual(ukcalc.blocking(found), [])
        self.assertTrue(any(what.startswith(evidence.DRIFT) for _, what in found))

    def test_a_late_rate_is_told_two_weeks_into_the_new_quarter(self):
        values = {"quarters": [{"to": "2027-03-31"}], "exchange": [{"to": "2027-03-31"}], "unparsed": ["요율: x"]}
        self.assertEqual(len(reference_health.uk_lines(values, datetime.date(2027, 4, 10))), 1)
        self.assertEqual(len(reference_health.uk_lines(values, datetime.date(2027, 4, 16))), 3)


if __name__ == "__main__":
    unittest.main()
