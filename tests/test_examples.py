"""품목을 고르기 전에 보이는 예시 품목(site/js/calc/examples.js): EU와 영국의 자료에 모두 있고, 이름이 그 코드의 업계 용어와 맞는지."""
import json
import pathlib
import shutil
import subprocess
import unittest

from tools.cn import korean
from tools.common.jsonio import read_json
from tools.publish import calc, factor, ukcalc

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = r"""
import fs from 'node:fs';
import { EXAMPLES, examplesIn } from './site/js/calc/examples.js';
import { estimate, search, unpack } from './site/js/calc/compute.js';
const { eu, uk, paths } = JSON.parse(fs.readFileSync(0, 'utf8'));
const book = unpack(eu);
console.log(JSON.stringify({
  all: EXAMPLES, eu: examplesIn(book.goods).map((one) => [one.good.code, one.name, one.good.sector, one.good.ko]),
  uk: examplesIn(uk.map(([code]) => ({ code }))).map((one) => one.good.code), none: examplesIn([]),
  home: examplesIn(book.goods).map((one) => one.good.defaults[0].row.origin),
  found: EXAMPLES.map(([code, name]) => search(book.goods, name.split(' ')[0], 999).some((good) => good.code === code)),
  sums: examplesIn(book.goods).map(({ good }) => { const now = estimate(book, paths[0], { good, choice: 0, mode: 'default', year: 2026, tonnes: 1, price: 80, carbon: null }); return [now.cost, now.costPerTonne, now.perTonne]; }),
}));
"""


@unittest.skipUnless(shutil.which("node"), "node가 없으면 화면의 셈은 시험하지 않는다")
class ExamplesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        body = {"eu": korean.for_goods(calc.public(read_json(calc.SOURCE), read_json(calc.GOODS)), korean.load(), 6), "uk": ukcalc.public(read_json(ukcalc.SOURCE), read_json(ukcalc.VALUES))["goods"], "paths": factor.public(read_json(factor.SOURCE))["paths"]}
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], input=json.dumps(body), capture_output=True, text=True, cwd=ROOT)
        assert done.returncode == 0, done.stderr
        cls.out = json.loads(done.stdout)

    def test_every_example_is_in_both_books(self):
        codes = [code for code, _ in self.out["all"]]
        self.assertEqual([row[0] for row in self.out["eu"]], codes)
        self.assertEqual(self.out["uk"], codes)
        self.assertEqual(self.out["none"], [])
        self.assertEqual({row[2] for row in self.out["eu"]}, {"steel", "aluminium", "cement", "fertilisers"})

    def test_the_example_names_find_the_same_goods(self):
        self.assertEqual(self.out["found"], [True] * len(self.out["all"]))

    def test_one_tonne_costs_what_the_table_says(self):
        self.assertEqual(self.out["home"], ["kr"] * len(self.out["all"]))   # 표의 설명이 '대한민국 기본값'이라고 적는다
        for cost, per_tonne, certificates in self.out["sums"]:
            self.assertGreater(cost, 0)
            self.assertAlmostEqual(cost, per_tonne)
            self.assertAlmostEqual(cost, certificates * 80)


if __name__ == "__main__":
    unittest.main()
