"""국가별 기본값 비교: 법령의 나라별 표를 읽어 만든 자료(tools/countries), 자료의 검사와 사이트에 싣는 꼴(tools/publish/countries.py),
화면 밖의 셈(site/js/countries/). 셈은 node로 돌리며, 저장소의 실제 자료를 쓴다."""
import copy
import json
import pathlib
import re
import shutil
import subprocess
import tempfile
import unittest

from tools.common.jsonio import read_json
from tools.countries import OTHER, amend, build, law, workbook
from tools.publish import calc, countries, factor

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCE, VALUES, NAMES = countries.SOURCE, countries.VALUES, countries.NAMES


class ValuesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.act, cls.tables = law.read()
        cls.values, cls.names = read_json(VALUES, {}), read_json(NAMES, {})

    def test_made_from_the_law(self):
        self.assertEqual(build.build(), self.values)
        self.assertEqual(pathlib.Path(VALUES).read_text(encoding="utf-8"), build.dump(self.values))
        self.assertEqual(self.values["builtFrom"]["act"], self.act)
        self.assertEqual(len(self.tables), len(self.names["countries"]) + 1)

    def test_known_values(self):
        at = {row: index for index, row in enumerate(self.values["rows"])}
        # 정정 규정 (EU) 2026/1740 부속서 I의 표에 적힌 값(열간압연 7208, 회색 포틀랜드 시멘트 2523 29 00)
        self.assertEqual(self.tables["Korea, Republic of (South Korea)"]["7208"][2], 2.118)
        self.assertEqual(self.values["values"]["CN"][at["7208"]][2], 3.187)
        self.assertEqual(self.values["values"]["KR"][at["25232900"]], [0.89, 0.06, 0.94, ""])
        self.assertEqual(self.values["values"]["VN"][at["25232900"]], 0)          # 표에 값이 없는 품목
        self.assertNotIn(0, self.values["values"]["XX"])                          # '그 밖의 나라와 영역'에는 모두 있다

    def test_same_as_the_commission_workbook(self):
        file = workbook.current()
        self.assertTrue(file)
        book, highest = workbook.read(file)
        self.assertEqual(workbook.compare(self.tables, book), [])
        self.assertGreater(sum(len([one for one in rows.values() if one]) for rows in book.values()), 5000)   # 빈 표끼리 견준 것이 아니다
        # 부속서 IV(생산국을 확인할 수 없는 전구물질)의 값은 모든 표의 가장 큰 총배출이다
        for code, top in highest.items():
            self.assertEqual(top, max(rows[code][2] for rows in self.tables.values() if rows.get(code)), code)
        self.assertEqual(set(highest), set(self.values["rows"]))
        # 하나라도 다르면 알린다
        moved = copy.deepcopy(self.tables)
        direct, indirect, total, routes = moved["China"]["7208"]
        moved["China"]["7208"] = (direct, indirect, round(total + 0.001, 3), routes)
        self.assertEqual([row[:2] for row in workbook.compare(moved, book)], [("China", "7208")])

    def test_the_amending_act_replaces_whole_sectors_from_its_year(self):
        at = {row: index for index, row in enumerate(self.values["rows"])}
        change, = self.values["changes"]
        self.assertEqual((change["from"], change["act"], change["sectors"]), (2027, "32026R2865", [["TR", "cement"], ["EG", "iron and steel"]]))
        before, after = self.values["values"], change["values"]
        # 개정 규정 (EU) 2026/2865 부속서 I의 표에 적힌 값
        self.assertEqual((before["EG"][at["7208"]], after["EG"][at["7208"]]), (0, [0.734, None, 0.734, "D"]))
        self.assertEqual((before["TR"][at["25232900"]], after["TR"][at["25232900"]]), (0, [0.824, 0.061, 0.885, ""]))
        self.assertEqual(after["EG"][at["720219"]], 0)                             # 새 행에도 값이 없는 품목
        cement = [index for row, index in at.items() if row.startswith("2523")]
        self.assertEqual([after["EG"][index] for index in cement], [before["EG"][index] for index in cement])   # 바뀌지 않은 부문은 그대로다
        moved = {code: sum(a != b for a, b in zip(before[code], after[code])) for code in after}
        self.assertEqual(moved, {"EG": 193, "TR": 6})

    def test_a_sector_read_only_in_part_stops(self):
        _, changed = amend.read(amend.CHANGES[0]["path"])
        short = [{**one, "rows": dict(list(one["rows"].items())[:-1])} for one in changed]
        with self.assertRaises(build.Unreadable):
            amend.merged(self.tables, short)
        with self.assertRaises(build.Unreadable):
            amend.merged(self.tables, [{**changed[0], "name": "Atlantis"}])

    def test_nations_must_be_named(self):
        fewer = {**self.names, "countries": self.names["countries"][1:]}
        with self.assertRaises(build.Unreadable):
            build.build(names=fewer)


class PublishTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.terms, cls.values, cls.names = read_json(SOURCE, {}), read_json(VALUES, {}), read_json(NAMES, {})

    def found(self, terms=None, values=None, names=None):
        return countries.problems(self.terms if terms is None else terms, self.values if values is None else values, self.names if names is None else names)

    def test_no_problems(self):
        self.assertEqual(self.found(), [])
        self.assertEqual([why for _, why in countries.problems(None, {}, {})], [f"자료({SOURCE}, {VALUES}, {NAMES})를 읽지 못함"])

    def test_broken_forms_stop(self):
        terms, values, names = copy.deepcopy(self.terms), copy.deepcopy(self.values), copy.deepcopy(self.names)
        terms["notes"][0]["evidence"] = [{**terms["notes"][0]["evidence"][0], "contains": ["no such sentence in the act"]}]
        drift = self.found(terms=terms)
        self.assertTrue(drift and all(what.startswith(countries.DRIFT) for _, what in drift))   # 근거가 어긋난 것은 알리기만 한다
        self.assertEqual(countries.blocking(drift), [])
        values["values"]["KR"][0] = [1, None, 5, ""]                              # 직접과 총배출이 맞지 않는다
        self.assertTrue(countries.blocking(self.found(values=values)))
        names["compare"] = ["CN"]                                                 # 대한민국이 빠졌다
        self.assertTrue(countries.blocking(self.found(names=names)))
        self.assertTrue(countries.blocking(self.found(values={**self.values, "values": {key: one for key, one in self.values["values"].items() if key != "CN"}})))
        change = self.values["changes"][0]
        self.assertTrue(countries.blocking(self.found(values={**self.values, "changes": [{**change, "from": 2026}]})))
        self.assertTrue(countries.blocking(self.found(values={**self.values, "changes": [{**change, "values": {"EG": change["values"]["EG"][:-1]}}]})))

    def test_public_form(self):
        body = countries.public(self.terms, self.values, self.names)
        text = json.dumps(body, ensure_ascii=False)
        self.assertNotIn("evidence", text)
        self.assertNotIn("collected/", text)
        self.assertEqual(body["compare"][0], "KR")
        self.assertEqual({len(row) for row in body["values"].values()}, {len(body["rows"])})
        self.assertEqual([(one["from"], sorted(one["values"]), one["sectors"]) for one in body["changes"]], [(2027, ["EG", "TR"], [["TR", "시멘트"], ["EG", "철강"]])])
        self.assertIn("2026/2865", body["changes"][0]["source"]["text"])
        # 메뉴의 설명에 적은 국가의 수
        said = re.search(r"countries: \{.*?detail: \"[^\"]*?(\d+)개국", (ROOT / "site/js/nav/map.js").read_text(encoding="utf-8"), re.S)
        self.assertEqual(int(said.group(1)), len(body["countries"]))


SCRIPT = r"""
import { readFileSync } from 'node:fs';
import { estimate, routesOf, unpack as unpackEu } from './site/js/calc/compute.js';
import * as C from './site/js/countries/compare.js';
import { sheet } from './site/js/countries/export.js';
import { lay, ticks } from './site/js/countries/swarm.js';
import { csvText } from './site/js/ui/csv.js';

const raw = JSON.parse(readFileSync(process.argv[1], 'utf8'));
const eu = unpackEu(raw.calc);
const book = C.unpack(raw.countries);
const path = raw.factor.paths[0];
const good = (code) => eu.goods.find((one) => one.code === code);
const near = (a, b) => Math.abs(a - b) < 1e-9;
const korea = { ...book, countries: book.countries.filter((one) => one.code === 'KR') };

// 대한민국의 값은 인증서 비용 추정의 결과와 같아야 한다(모든 품목, 세부 품목, 해)
const apart = []; let same = 0;
for (const one of eu.goods) one.defaults.forEach((pair, choice) => { for (const year of [2026, 2027, 2028]) {
  const there = estimate(eu, path, { good: one, choice, mode: 'default', year, tonnes: 1, price: 0 });
  const here = C.rows(korea, eu, path, { good: one, choice, year }).countries[0];
  if (here && near(there.perTonne, here.certificates) && near(there.embedded, here.marked) && there.route === here.route && (pair.row.origin === 'kr') === here.own) same += 1;
  else apart.push([one.code, choice, year]);
} });

// 모든 품목에서 모든 국가의 값을 셈할 수 있어야 한다
const odd = [];
for (const one of eu.goods) one.defaults.forEach((pair, choice) => {
  const found = C.rows(book, eu, path, { good: one, choice, year: 2026 });
  if (found.countries.length !== book.countries.length || !found.other) odd.push(`${one.code} 수`);
  for (const row of [...found.countries, found.other]) if (![row.total, row.marked, row.certificates, row.benchmark].every(Number.isFinite) || row.certificates < 0 || (routesOf(one).length > 0) !== Boolean(row.route)) odd.push(`${one.code} ${row.code}`);
});

const coil = C.rows(book, eu, path, { good: good('72081000'), year: 2026 });
const cement = C.rows(book, eu, path, { good: good('25232900'), year: 2027 });
const pairOf = (code) => good(code).defaults[0];
const later = Object.fromEntries([2026, 2027, 2028].map((year) => [year, C.rows(book, eu, path, { good: good('72081000'), year }).countries.find((row) => row.code === 'EG')]));
const at = (found, code) => found.countries.find((row) => row.code === code);
const brief = (row) => row && { own: row.own, total: row.total, markup: row.markup, marked: row.marked, route: row.route, benchmark: row.benchmark, certificates: row.certificates };
const rows = [['가', 1], ['나', 2], ['다', 2], ['라', 3]].map(([ko, total], index) => ({ code: `A${index}`, ko, own: true, total, certificates: total }));
const spots = [0, 1, 2, 3, 30, 31, 90];
const laid = lay(spots, 10);
const file = sheet(coil, { good: good('72081000'), text: 'Hot-rolled', year: 2026 });
console.log(JSON.stringify({
  apart: apart.slice(0, 5), same, odd: odd.slice(0, 5),
  coil: Object.fromEntries(['KR', 'CN', 'TH', 'VN'].map((code) => [code, brief(at(coil, code))])), other: brief(coil.other),
  cement: { KR: brief(at(cement, 'KR')), VN: brief(at(cement, 'VN')), other: brief(cement.other) },
  later: Object.fromEntries(Object.entries(later).map(([year, row]) => [year, brief(row)])), turkey: brief(at(cement, 'TR')),
  revised: ['72081000', '25232900', '76011010'].map((code) => C.revised(book, pairOf(code)).map((one) => [one.code, one.from, one.before.total, one.before.own, one.after.total, one.after.own])),
  place: [C.placeOf(rows, 'A1', 'value'), C.placeOf(rows, 'A3', 'value'), C.placeOf([...rows, { code: 'ZZ', ko: '하', own: false, total: 0.1 }], 'ZZ', 'value')],
  order: C.byValue([rows[3], rows[2], rows[1], rows[0]], 'value').map((row) => row.ko),
  gap: [C.gap(rows[3], rows[1], 'value'), C.gap(rows[3], { total: 0 }, 'value')],
  chosen: C.chosen(book, ['CN', 'QQ', 'KR', 'CN', 'JP']),
  laid, clear: spots.every((x, i) => spots.every((y, j) => i === j || laid.levels[i] !== laid.levels[j] || Math.abs(x - y) >= 10)),
  ticks: [ticks(8.23), ticks(1.49), ticks(0)],
  sheet: { head: file[0], size: file.length, width: [...new Set(file.map((row) => row.length))], first: file[1], last: file[file.length - 1], lines: csvText(file).trim().split('\r\n').length },
}));
"""


@unittest.skipUnless(shutil.which("node"), "node가 없는 환경에서는 화면 코드를 시험하지 않는다")
class CompareTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        read = lambda name: read_json(name, None)
        body = {"countries": countries.public(read(SOURCE), read(VALUES), read(NAMES)), "calc": calc.public(read(calc.SOURCE), read(calc.GOODS)), "factor": factor.public(read(factor.SOURCE))}
        with tempfile.TemporaryDirectory() as folder:
            file = pathlib.Path(folder) / "book.json"
            file.write_text(json.dumps(body, ensure_ascii=False), encoding="utf-8")
            done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT, str(file)], capture_output=True, text=True, cwd=ROOT)
        if done.returncode:
            raise AssertionError(done.stderr[-1500:])
        cls.out = json.loads(done.stdout)

    def test_korea_equals_the_estimate(self):
        self.assertEqual(self.out["apart"], [])
        self.assertGreater(self.out["same"], 1500)

    def test_every_nation_has_a_value(self):
        self.assertEqual(self.out["odd"], [])

    def test_certificates_by_hand(self):
        # 2026년: 총배출 × 1.10 − 벤치마크 × 97.5%. 고로·전로(C) 1.370, 철스크랩·전기로(E) 0.072
        coil = self.out["coil"]
        self.assertAlmostEqual(coil["KR"]["certificates"], 2.118 * 1.1 - 1.370 * 0.975, 9)
        self.assertAlmostEqual(coil["CN"]["certificates"], 3.187 * 1.1 - 1.370 * 0.975, 9)
        self.assertEqual((coil["TH"]["route"], coil["TH"]["benchmark"]), ("E", 0.072))   # 기본값은 더 낮지만 벤치마크도 낮아 인증서는 더 많다
        self.assertAlmostEqual(coil["TH"]["certificates"], 1.92 * 1.1 - 0.072 * 0.975, 9)
        self.assertLess(coil["TH"]["total"], coil["KR"]["total"])
        self.assertGreater(coil["TH"]["certificates"], coil["KR"]["certificates"])
        self.assertTrue(all(row["own"] for row in coil.values()))

    def test_the_year_of_import_picks_the_table(self):
        later = self.out["later"]
        # 이집트의 열간압연 제품: 2026년에는 표에 값이 없어 '그 밖의 나라와 영역'의 값, 2027년부터는 개정 규정의 값
        self.assertEqual((later["2026"]["own"], later["2026"]["total"]), (False, self.out["other"]["total"]))
        self.assertEqual([(later[year]["own"], later[year]["total"], later[year]["route"]) for year in ("2027", "2028")], [(True, 0.734, "D")] * 2)
        self.assertAlmostEqual(later["2027"]["marked"], 0.734 * 1.2, 9)
        self.assertEqual((self.out["turkey"]["own"], self.out["turkey"]["total"]), (True, 0.885))
        self.assertEqual(self.out["revised"], [[["EG", 2027, 4.049, False, 0.734, True]], [["TR", 2027, 1.44, False, 0.885, True]], []])

    def test_missing_values_use_the_other_table(self):
        cement = self.out["cement"]
        self.assertFalse(cement["VN"]["own"])
        self.assertEqual({**cement["VN"], "own": True}, {**cement["other"], "own": True})
        self.assertEqual((cement["KR"]["own"], cement["KR"]["markup"]), (True, 20))

    def test_order_place_and_gap(self):
        self.assertEqual(self.out["order"], ["가", "나", "다", "라"])
        self.assertEqual(self.out["place"], [{"place": 2, "of": 4, "ties": 1}, {"place": 4, "of": 4, "ties": 0}, None])
        self.assertEqual(self.out["gap"], [50, None])
        self.assertEqual(self.out["chosen"], ["KR", "CN", "JP"])

    def test_dots_do_not_overlap(self):
        self.assertTrue(self.out["clear"])
        self.assertEqual(self.out["laid"]["levels"][0], 0)
        self.assertEqual(self.out["ticks"], [[0, 2, 4, 6, 8, 10], [0, 0.5, 1, 1.5], [0, 1]])

    def test_sheet(self):
        sheet = self.out["sheet"]
        nations = len(read_json(NAMES, {})["countries"])
        self.assertEqual(sheet["size"], nations + 2)                              # 머리글, 모든 국가, '그 밖의 나라와 영역'
        self.assertEqual(sheet["lines"], sheet["size"])
        self.assertEqual(sheet["width"], [len(sheet["head"])])
        self.assertEqual(sheet["last"][2:6], ["XX", OTHER, "그 밖의 나라와 영역", "other countries and territories"])


if __name__ == "__main__":
    unittest.main()
