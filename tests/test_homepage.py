"""회사 홈페이지가 받아 쓰는 자료 묶음(tools/publish/homepage/)."""
import hashlib
import json
import pathlib
import tempfile
import unittest
from unittest import mock

from tools.publish import homepage
from tools.publish.homepage import check, days, pack, rows

NEWS = {"limit": 2, "tiers": ["A", "B"], "importance": ["높음"], "topics": ["law"], "moreTiers": {"ledger": "A"}}
CHOICE = {"on": True, "sectors": ["steel"], "rules": ["a"], "news": NEWS}
CONFIG = {"url": "https://example.org/", "builtAt": "2026-12-26T00:21:05+09:00", "lastCollected": "2026-12-25T07:06:42+09:00", "priceChecked": "2026-12-24T07:05:10+09:00"}


def item(number, **more):
    return {"id": f"n{number}", "published": f"2026-12-{number:02d}", "listed": "2026-12-20", "title": f"제목 {number}", "summary": "요약", "topic": "law", "importance": "높음", "sourceCode": "eu", "sourceName": "EU",
            "link": "https://europa.eu/1"} | more


def sample():
    """검사를 모두 통과하는 묶음"""
    default = {"text": "Steel", "route": "C", "benchmark": [1.3, 1.2], "total": 2.0, "direct": 1.5, "indirect": 0.5, "origin": "kr"}
    return {
        "prices": ({"prices": [{"period": "2026-Q3", "kind": "quarter", "label": "2026년 3분기", "from": "2026-07-01", "to": "2026-09-30", "published": "", "value": 82.32, "assumed": False}]}, "2026-10-05"),
        "goods": ([{"code": "72081000", "text": "Flat-rolled", "sector": "steel", "b": [[1.3, "C", 1]], "defaults": [default]}], "2026-07-31"),
        "calc": ({"asOf": "2026-11-18", "markups": [1], "cscf": {"2026": 100}, "periods": [{"from": 2026, "to": 2027}, {"from": 2028, "to": 2030}], "factor": {"2026": 97.5}, "routes": {"C": "탄소강"}, "rules": {"a": "b"}}, "2026-11-18"),
        "uk": ({"quarters": [{"period": "2027-Q1", "label": "2027년 1분기", "from": "2027-01-01", "to": "2027-03-31", "published": "2026-12-17", "rates": {"steel": 10.33}}]}, "2026-12-17"),
        "duties": ([{"id": "d", "date": "2027-09-30", "scheme": "eu", "title": "신고", "who": "수입자", "basis": "제6조", "link": "https://europa.eu"}], "2026-12-25"),
        "rules": ([{"id": "a", "name": "규정", "official": "Regulation", "stage": "시행 중", "summary": "요약", "status": "적용", "link": "https://europa.eu"}], "2026-12-25"),
        "news": ({"items": [{"id": "n1", "date": "2026-12-01", "dated": "published", "revised": "", "title": "가", "summary": "나", "topic": "law", "source": "EU", "link": "https://europa.eu"}], "withdrawn": []}, "2026-12-01"),
        "checklist": ([{"title": "사업장", "items": [1]}], "2026-12-21"),
        "precursors": ([{"sector": "steel", "steps": [1]}], "2026-12-22"),
    }


def stored(**more):
    """알릴 것이 없는 저장소의 자료"""
    return {"prices": [{"period": "2026-Q3"}], "uk": [{"period": "2027-Q1"}], "rules": [{"id": "a", "next": "신고", "nextDate": "2027-09-30"}], "duties": [{"kind": "신고", "roles": ["수입자"]}], "items": [], "registry": {}} | more


class NewsTest(unittest.TestCase):
    TIERS = {"eu": "A", "kr": "B", "press": "C"}

    def picked(self, items):
        return [row["id"] for row in rows.news(items, NEWS, self.TIERS)["items"]]

    def test_newest_first_and_no_more_than_the_limit(self):
        self.assertEqual(self.picked([item(1), item(3), item(2)]), ["n3", "n2"])

    def test_private_press_and_briefs_are_left_out(self):
        self.assertEqual(self.picked([item(1, sourceCode="press"), item(2, brief=True), item(4, importance="낮음"), item(5, topic="events"), item(6, sourceCode="kr")]), ["n6"])

    def test_the_listed_day_stands_in_for_a_missing_published_day(self):
        told = rows.news([item(1), item(2, published="", listed="2026-12-22")], NEWS, self.TIERS)["items"]
        self.assertEqual([(row["id"], row["date"], row["dated"]) for row in told], [("n2", "2026-12-22", "listed"), ("n1", "2026-12-01", "published")])

    def test_withdrawn_and_revised_items_can_be_told_from_ones_pushed_out(self):
        told = rows.news([item(1, withdrawn={"at": "2026-12-23T09:00:00+09:00", "reason": "틀림"}), item(2, revised="2026-12-24")], NEWS, self.TIERS)
        self.assertEqual((told["withdrawn"], told["items"][0]["revised"]), ([{"id": "n1", "at": "2026-12-23"}], "2026-12-24"))
        self.assertEqual(days.news(told), "2026-12-24")

    def test_an_item_joined_to_another_is_told_with_the_one_that_is_left(self):
        merged = [{"id": "n1", "into": "n2", "at": "2026-12-21T09:00:00+09:00"}, {"id": "n2", "into": "n3", "at": "2026-12-22T09:00:00+09:00"}, {"id": "n8", "into": "n9", "at": "2026-12-20T09:00:00+09:00"}]
        told = rows.news([item(3)], NEWS, self.TIERS, merged)["withdrawn"]
        self.assertEqual(told, [{"id": "n2", "at": "2026-12-22", "into": "n3"}, {"id": "n1", "at": "2026-12-21", "into": "n3"}, {"id": "n8", "at": "2026-12-20"}])  # 여러 번 묶인 것은 끝까지 따라가고, 남은 소식이 없으면 into가 없다

    def test_an_item_brought_back_after_being_joined_is_not_told_as_gone(self):
        merged = [{"id": "n1", "into": "n2", "at": "2026-12-21T09:00:00+09:00"}]
        self.assertEqual(rows.news([item(1), item(2)], NEWS, self.TIERS, merged)["withdrawn"], [])
        merged += [{"id": "n2", "into": "n1", "at": "2026-12-22T09:00:00+09:00"}, {"id": "n8", "into": "n9", "at": "2026-12-20T09:00:00+09:00"}]    # 되살린 뒤에 거꾸로 묶음
        self.assertEqual(rows.news([item(1)], NEWS, self.TIERS, merged)["withdrawn"], [{"id": "n2", "at": "2026-12-22", "into": "n1"}, {"id": "n8", "at": "2026-12-20"}])

    def test_a_change_shows_in_the_prints_even_when_the_item_is_not_listed_and_has_no_revised_day(self):
        before = [item(1), item(2), item(3), item(4, sourceName="예전 이름")]
        after = [item(1, summary="고친 요약"), item(2, importance="낮음"), item(3, withdrawn={"at": "2026-12-23T09:00:00+09:00"}), item(4, sourceName="새 이름")]
        old, new = (rows.news(items, NEWS, self.TIERS) for items in (before, after))
        self.assertNotIn("n1", [row["id"] for row in old["items"]])     # 목록의 끝(limit)에서 밀려난 소식
        self.assertEqual({key for key in old["prints"] if old["prints"][key] != new["prints"].get(key)}, {"n1", "n2", "n3"})
        self.assertEqual((set(old["prints"]), set(new["prints"])), ({"n1", "n2", "n3", "n4"}, {"n1", "n2", "n4"}))

    def test_a_source_missing_from_the_registry_takes_the_tier_in_the_settings_or_is_reported(self):
        registry = {"sources": [{"code": "eu", "tier": "A"}]}
        tiers = rows.tiers(registry, NEWS)
        items = [item(1, sourceCode="ledger"), item(2, sourceCode="stranger"), item(3, sourceCode="stranger", importance="낮음")]
        self.assertEqual([row["id"] for row in rows.news(items, NEWS, tiers)["items"]], ["n1"])
        self.assertEqual([what for where, what in check.tells(stored(items=items, registry=registry), CHOICE) if where == "news"], ["등급을 모르는 출처: stranger, 소식 1건. 설정의 moreTiers에 등급을 적을 것"])


class ShapeTest(unittest.TestCase):
    """홈페이지와 약속한 v1의 칸. 여기의 시험이 틀리면 칸을 되돌리거나 새 판을 만든다."""

    def test_prices(self):
        book = {"source": {"name": "EU", "url": "https://europa.eu", "note": "안 싣는 칸"}, "unit": "유로", "updated": "2026-10-05",
                "prices": [{"period": "2026-Q3", "kind": "quarter", "label": "2026년 3분기", "from": "2026-07-01", "to": "2026-09-30", "published": "2026-10-05", "value": 82.32, "raw": "안 싣는 칸"}]}
        made = rows.prices(book)
        self.assertEqual(set(made), {"source", "unit", "updated", "prices", "upcoming", "revisions", "unparsed"})
        self.assertEqual(set(made["prices"][0]), {"period", "kind", "label", "from", "to", "published", "value", "assumed"})
        self.assertEqual((set(made["source"]), made["prices"][0]["assumed"]), ({"name", "url"}, False))

    def test_guessed_corrected_and_unread_prices_are_passed_on(self):
        week = {"period": "2027-01-11", "kind": "week", "label": "2027년 2주", "from": "2027-01-11", "to": "2027-01-17", "published": "2027-01-18", "value": 80.5, "assumed": True}
        fixed = {"period": "2026-Q3", "was": 82.32, "now": 82.4, "at": "2027-01-04"}
        made = rows.prices({"prices": [week], "revisions": [fixed], "unparsed": ["First half 2027 | 80.10"]})
        self.assertEqual((made["prices"][0]["assumed"], made["revisions"], made["unparsed"]), (True, [fixed], ["First half 2027 | 80.10"]))

    def test_every_default_value_of_a_product_is_listed(self):
        white, grey = ({"text": "White clinker", "total": 1.23, "direct": 1.19, "indirect": 0.04, "origin": "kr"}, {"text": "Other clinker including grey clinker", "total": 0.92, "direct": 0.88, "indirect": 0.03, "origin": "kr"})
        good = {"code": "25231000", "text": "Cement clinkers", "sector": "cement", "b": [], "defaults": [{"row": 0, "route": "B", "benchmark": [0.859, 0.859]}, {"row": 1, "route": "A", "benchmark": [0.666, 0.666]}]}
        made = rows.goods({"goods": [good, good | {"code": "27160000", "sector": "electricity"}], "rows": [white, grey]}, ["cement"])
        self.assertEqual([one["code"] for one in made], ["25231000"])
        self.assertEqual([(one["text"], one["route"], one["total"]) for one in made[0]["defaults"]], [("White clinker", "B", 1.23), ("Other clinker including grey clinker", "A", 0.92)])
        self.assertEqual((set(made[0]), set(made[0]["defaults"][0])), ({"code", "text", "sector", "b", "defaults"}, {"text", "route", "benchmark", "total", "direct", "indirect", "origin"}))

    def test_the_factor_in_force_is_found_by_its_key_and_the_years_of_the_benchmarks_are_told(self):
        terms = {"asOf": "2026-11-18", "markups": [{"sectors": ["steel"], "values": {"2026": 10}, "evidence": {}}], "cscf": {"values": {"2026": 100}}, "routes": [{"key": "C", "name": "탄소강"}],
                 "periods": [{"key": 1, "from": 2026, "to": 2027, "evidence": {}}, {"key": 2, "from": 2028, "to": 2030, "evidence": {}}]}
        made = rows.rates(terms, {"paths": [{"key": "proposed", "values": {"2028": 91.5}}, {"key": "current", "values": {"2028": 90}}]})
        self.assertEqual((made["factor"], made["periods"]), ({"2028": 90}, [{"from": 2026, "to": 2027}, {"from": 2028, "to": 2030}]))
        self.assertEqual(set(made["rules"]), {"markups", "cscf", "benchmark"})

    def test_a_year_without_a_correction_factor_is_worked_out_as_on_this_site(self):
        self.assertIn("value: 100, assumed: true", pathlib.Path("site/js/calc/tables.js").read_text(encoding="utf-8"))   # 화면의 계산이 바뀌면 아래의 글도 함께 고친다
        terms = {"asOf": "", "markups": [], "cscf": {"values": {}}, "periods": [], "routes": []}
        self.assertIn("100을 쓴다", rows.rates(terms, {"paths": [{"key": "current", "values": {}}]})["rules"]["cscf"])

    def test_only_what_concerns_the_rates_is_told_of_the_uk(self):
        values = {"quarters": [{"published": "2026-12-17"}], "revisions": [{"what": "rates", "period": "2027-Q1", "was": 1, "now": 2, "at": "2027-01-05"}, {"what": "defaults", "goods": 3, "at": "2027-02-01"}],
                  "unparsed": ["요율: 2027-Q2: 빠진 부문 steel", "환율: 표가 없음"]}
        made = rows.uk({"ratesUpdated": "2026-12-17", "quarters": []}, values)
        self.assertEqual((made["revisions"], made["unparsed"]), ([{"period": "2027-Q1", "was": 1, "now": 2, "at": "2027-01-05"}], ["2027-Q2: 빠진 부문 steel"]))
        self.assertEqual(days.uk(values), "2027-01-05")

    def test_precursors_outside_the_chosen_sectors_are_left_out(self):
        self.assertEqual([one["sector"] for one in rows.precursors({"sectors": [{"sector": "steel", "steps": []}, {"sector": "electricity", "steps": []}]}, ["steel"])], ["steel"])


class DayTest(unittest.TestCase):
    """기준일은 손으로 적은 날이 아니라 값이 바뀐 날이다."""

    def test_the_goods_are_dated_by_the_later_of_the_two_laws(self):
        with tempfile.TemporaryDirectory() as folder:
            tables, laws = pathlib.Path(folder) / "tables.json", pathlib.Path(folder) / "laws.json"
            tables.write_text(json.dumps({"items": [{"name": "benchmarks", "celex": "1"}, {"name": "defaults", "celex": "2"}, {"name": "other", "celex": "3"}]}), encoding="utf-8")
            laws.write_text(json.dumps([{"celex": "1", "date": "2025-12-22"}, {"celex": "2", "date": "2026-07-31"}, {"celex": "3", "date": "2027-01-01"}]), encoding="utf-8")
            self.assertEqual(days.goods(str(tables), str(laws)), "2026-07-31")

    def test_the_stored_laws_and_template_have_days(self):
        self.assertRegex(days.goods(), r"^\d{4}-\d{2}-\d{2}$")
        self.assertRegex(days.checklist(), r"^\d{4}-\d{2}-\d{2}$")


class CheckTest(unittest.TestCase):
    def test_a_whole_bundle_passes(self):
        self.assertEqual(check.stops(sample()), [])

    def test_a_lost_column_stops_the_bundle(self):
        bodies = sample()
        del bodies["prices"][0]["prices"][0]["assumed"]
        self.assertEqual(check.stops(bodies), [("prices", "'assumed' 칸이 빈 줄 1개")])

    def test_a_missing_day_or_benchmark_stops_the_bundle(self):
        bodies = sample()
        bodies["checklist"] = (bodies["checklist"][0], "")
        bodies["goods"][0][0]["defaults"][0]["benchmark"] = [1.3]
        self.assertEqual(check.stops(bodies), [("checklist", "기준일이 날짜가 아님"), ("goods", "기본값의 'benchmark' 칸이 비었거나 틀림")])

    def test_a_new_column_in_the_prices_or_rates_is_reported(self):
        told = check.tells(stored(prices=[{"period": "1", "guessed": True}], uk=[{"period": "1", "provisional": True}]), CHOICE)
        self.assertEqual([(where, what.split(".")[0]) for where, what in told], [("prices", "처음 보는 칸: guessed"), ("uk", "처음 보는 칸: provisional")])

    def test_a_column_that_may_be_empty_is_reported_when_no_row_has_it(self):
        told = check.tells(stored(rules=[{"id": "a", "following": "이름이 바뀐 next", "nextDate": "2027-09-30"}, {"id": "b"}]), CHOICE)
        self.assertEqual([(where, what.split(".")[0]) for where, what in told], [("rules", "자료에 하나도 없는 칸: next")])


class PackTest(unittest.TestCase):
    def test_the_fingerprint_is_of_the_written_file_and_no_build_time_is_kept(self):
        listed = pack.manifest(sample(), CONFIG)
        self.assertEqual(listed["files"]["news"]["sha256"], hashlib.sha256(pack.text(sample()["news"][0]).encode("utf-8")).hexdigest())
        self.assertEqual((listed["files"]["news"]["rows"], listed["files"]["prices"]["rows"], listed["version"]), (1, 1, 1))
        self.assertEqual((listed["collected"], listed["priceChecked"]), ("2026-12-25", "2026-12-24"))
        self.assertEqual(listed, pack.manifest(sample(), CONFIG | {"builtAt": "2026-12-26T01:40:00+09:00"}))   # 자료가 같으면 목록도 같아 사이트를 다시 싣지 않는다

    def test_a_damaged_file_is_found(self):
        with tempfile.TemporaryDirectory() as folder:
            pack.save(folder, sample(), CONFIG)
            inside = pathlib.Path(folder) / pack.FOLDER
            self.assertEqual(pack.verify(inside)[1], [])
            (inside / "prices.json").write_text((inside / "prices.json").read_text(encoding="utf-8").replace("82.32", "83.32"), encoding="utf-8")
            (inside / "goods.json").write_text("{", encoding="utf-8")
            self.assertEqual([where for where, _ in pack.verify(inside)[1]], ["prices", "goods"])


class WriteTest(unittest.TestCase):
    """설정 파일(SOURCE)의 지금 값과 상관없이 돈다."""

    def written(self, settings, bodies=None):
        with tempfile.TemporaryDirectory() as folder:
            source, out = pathlib.Path(folder) / "homepage.json", pathlib.Path(folder) / "out"
            out.mkdir()
            source.write_text(settings if isinstance(settings, str) else json.dumps(settings), encoding="utf-8")
            with mock.patch.object(homepage, "SOURCE", str(source)), mock.patch.object(homepage, "collect", return_value=bodies or sample()), mock.patch.object(homepage, "notes", return_value=[]):
                count, told = homepage.write(out, [], CONFIG)
            return count, told, sorted(path.name for path in out.rglob("*.json"))

    def test_nothing_is_written_while_it_is_off(self):
        self.assertEqual(self.written(CHOICE | {"on": False}), (0, [], []))

    def test_the_files_and_the_list_are_written_while_it_is_on(self):
        count, told, names = self.written(CHOICE)
        self.assertEqual((count, told, len(names)), (pack.FILES, [], 10))

    def test_a_broken_settings_file_is_reported(self):
        self.assertIn("읽지 못함", self.written('{"on": true,}')[1][0][1])
        self.assertEqual(self.written({"on": "true"})[1], [("설정", "on이 true나 false가 아님")])
        self.assertEqual(self.written({"on": True})[1], [("설정", "sectors, rules, news 가운데 빠졌거나 꼴이 틀린 칸이 있음")])
        self.assertEqual(self.written(CHOICE | {"news": NEWS | {"moreTiers": {"ledger": "a"}}}), (0, [("설정", "news.moreTiers의 ledger: 등급 'a'은 A, B, C 가운데 하나가 아님")], []))

    def test_a_problem_leaves_only_the_bundle_out(self):
        bodies = sample()
        bodies["duties"] = ([], "2026-12-25")
        count, told, names = self.written(CHOICE, bodies)
        self.assertEqual((count, names, told), (0, [], [("묶음을 뺌", "duties: 비어 있음")]))

    def test_the_settings_in_the_repository_are_sound(self):
        self.assertEqual(homepage.settings()[1], [])


if __name__ == "__main__":
    unittest.main()
