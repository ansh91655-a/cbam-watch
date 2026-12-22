"""영국 CBAM 비용 추정의 셈(site/js/ukcalc/)과 조건을 남기는 일(site/js/views/ukcalc/memory.js). 화면 요소를 다루지 않는 부분만 node로 본다.

셈의 근거: 2026년 재정법 제149조(1), SI 2026/995 제4조와 제5조, SI 2026/809 제12조와 제13조, SI 2026/1330 제4조(4C 삽입), 국세청 고시의 환산 규칙."""
import json
import pathlib
import shutil
import subprocess
import unittest

SCRIPT = r"""
import { byQuarter, CUSTOM, estimate, exchangeOf, rateOf, roundIntensity, startQuarter, unpack } from './site/js/ukcalc/compute.js';
import { effectivePrice, floorPence, relief } from './site/js/ukcalc/relief.js';
import { basketRows } from './site/js/ukcalc/export.js';
import { pack, restore } from './site/js/views/ukcalc/memory.js';

const book = unpack({
  goods: [['72081000', 'Flat-rolled', 'steel', 2.722], ['31021019', 'Urea', 'fertilisers', 1.392]],
  quarters: [
    { period: '2027-Q2', label: '2027년 2분기', from: '2027-04-01', to: '2027-06-30', rates: { steel: 11, fertilisers: 1.7 } },
    { period: '2027-Q1', label: '2027년 1분기', from: '2027-01-01', to: '2027-03-31', rates: { steel: 10.33, fertilisers: 1.55 } },
  ],
  exchange: [{ period: '2027-Q1', won: 1790.0063, euro: 1.1866 }, { period: '2027-Q2', won: 1800, euro: 1.2 }],
});
const steel = book.goods[0];
const base = { good: steel, mode: 'default', intensity: '', tonnes: 100, quarter: '2027-Q1', rate: '', relief: { how: 'none' } };
const korean = (more) => ({ how: 'production', entry: 'effective', effective: 3900, headline: '', free: '', support: '', covered: '', rate: 1790.0063, ...more });
const at = (more) => estimate(book, { ...base, ...more });

console.log(JSON.stringify({
  plain: at({}),
  actual: at({ mode: 'actual', intensity: 2.1034567, tonnes: 1234.5 }),
  waiting: [at({ mode: 'actual' }), at({ quarter: CUSTOM }), estimate(book, { ...base, good: null })],
  custom: at({ quarter: CUSTOM, rate: 20 }).charge,
  relieved: at({ mode: 'actual', intensity: 2.1034567, tonnes: 1234.5, relief: korean({}) }),
  partly: at({ relief: korean({ covered: 1 }) }).relief,
  over: at({ relief: korean({ effective: 90000 }) }),
  tooMuch: at({ relief: korean({ covered: 9 }) }).relief.covered,
  weightless: at({ tonnes: 0, relief: korean({}) }),
  noPrice: at({ relief: korean({ effective: '' }) }).relief,
  built: [effectivePrice({ entry: 'build', headline: 10500, free: 60, support: 300 }), effectivePrice({ entry: 'build', headline: 100, free: 100, support: 5 }), effectivePrice({ entry: 'build', headline: '' })],
  pence: [floorPence(10.1), floorPence(5657.6419), floorPence(0.0099), floorPence(1.15)],
  gov: relief({ how: 'production', entry: 'effective', effective: 9.55, covered: '', rate: 1 }, 1, 100000).total,
  rates: [rateOf(book, base), rateOf(book, { ...base, quarter: '2030-Q1' }), rateOf(book, { ...base, good: book.goods[1] })],
  start: ['2026-12-23', '2027-02-01', '2027-05-05', '2027-09-01'].map((day) => startQuarter(book, day)),
  money: [exchangeOf(book, '2027-Q1').won, exchangeOf(book, 'custom').won, exchangeOf({ exchange: [] }, '2027-Q1')],
  quarters: byQuarter(book, base).map((row) => [row.quarter.period, Number(row.now.charge.toFixed(2))]),
  rounded: [roundIntensity(2.1034567), roundIntensity(1.000005)],
  sheet: basketRows(book, [base, { ...base, good: book.goods[1], tonnes: 50 }, { ...base, mode: 'actual' }]),
  kept: restore(JSON.parse(JSON.stringify(pack({ ...base, relief: korean({}) }))), book),
  broken: [restore({ code: '99999999' }, book), restore({ code: '72081000', mode: 'x', tonnes: -5, quarter: '2031-Q1', relief: { how: 'y', rate: 'z' } }, book)],
}));
"""


@unittest.skipUnless(shutil.which("node"), "node가 없는 환경에서는 화면 코드를 시험하지 않는다")
class UkCalcTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = pathlib.Path(__file__).resolve().parent.parent
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], capture_output=True, text=True, cwd=root)
        if done.returncode:
            raise AssertionError(done.stderr[-2000:])
        cls.out = json.loads(done.stdout)

    def test_default_values_give_weight_times_value_times_rate(self):
        plain = self.out["plain"]
        self.assertAlmostEqual(plain["emissions"], 272.2, places=6)
        self.assertAlmostEqual(plain["charge"], 272.2 * 10.33, places=6)
        self.assertAlmostEqual(plain["chargePerTonne"], 28.11826, places=6)
        self.assertEqual((plain["due"], plain["relieved"], plain["relief"]), (plain["charge"], 0, None))

    def test_actual_emissions_use_the_intensity_rounded_to_five_decimals(self):
        self.assertEqual(self.out["rounded"], [2.10346, 1.00001])
        self.assertAlmostEqual(self.out["actual"]["emissions"], 1234.5 * 2.10346, places=6)
        self.assertEqual(self.out["waiting"], [None, None, None])
        self.assertAlmostEqual(self.out["custom"], 272.2 * 20, places=6)

    def test_relief_is_converted_and_rounded_down_to_the_penny(self):
        now = self.out["relieved"]
        self.assertAlmostEqual(now["relief"]["foreign"], 3900 * 2.10346 * 1234.5, places=4)
        self.assertEqual(now["relief"]["total"], 5657.64)
        self.assertEqual(now["relieved"], 5657.64)
        self.assertAlmostEqual(now["due"], now["charge"] - 5657.64, places=6)
        self.assertAlmostEqual(now["duePerTonne"] * 1234.5, now["due"], places=6)
        self.assertEqual(self.out["pence"], [10.1, 5657.64, 0, 1.15])
        self.assertEqual(self.out["gov"], 955000)            # 영국 정부 안내의 예: 실효 탄소가격 9.55 × 100,000 tCO2e

    def test_relief_never_exceeds_the_charge_and_covers_only_priced_emissions(self):
        over = self.out["over"]
        self.assertTrue(over["capped"])
        self.assertEqual((over["relieved"], over["due"], over["duePerTonne"]), (over["charge"], 0, 0))
        self.assertAlmostEqual(self.out["partly"]["perTonne"], 3900 / 1790.0063, places=9)
        self.assertFalse(self.out["partly"]["whole"])
        self.assertEqual(self.out["tooMuch"], 2.722)          # 제도가 적용된 양은 내재배출량을 넘지 못한다
        self.assertIsNone(self.out["noPrice"])

    def test_an_empty_weight_still_shows_the_amount_for_one_tonne(self):
        none = self.out["weightless"]
        self.assertEqual((none["charge"], none["due"]), (0, 0))
        self.assertAlmostEqual(none["duePerTonne"], 2.722 * 10.33 - 3900 * 2.722 / 1790.0063, places=6)

    def test_the_effective_price_leaves_out_free_allowances_and_support(self):
        self.assertEqual(self.out["built"], [3900, 0, None])

    def test_the_quarter_of_import_decides_the_rate_and_the_exchange_rate(self):
        self.assertEqual(self.out["rates"], [10.33, None, 1.55])
        self.assertEqual(self.out["start"], ["2027-Q1", "2027-Q1", "2027-Q2", "2027-Q2"])
        self.assertEqual(self.out["money"], [1790.0063, 1800, None])
        self.assertEqual(self.out["quarters"], [["2027-Q1", 2811.83], ["2027-Q2", 2994.2]])

    def test_the_sheet_adds_up_and_leaves_out_what_cannot_be_estimated(self):
        sheet = self.out["sheet"]
        self.assertEqual(len(sheet["rows"]), 4)                # 머리 줄, 추정 둘, 합계
        self.assertEqual(sheet["rows"][1][:7], ["72081000", "Flat-rolled", "steel", "default value", "2027-Q1", 100, 10.33])
        self.assertEqual(sheet["rows"][-1][0], "total")
        self.assertEqual(sheet["rows"][-1][11], round(sheet["rows"][1][11] + sheet["rows"][2][11], 2))
        self.assertIsNone(sheet["lines"][2]["now"])

    def test_kept_conditions_come_back_and_broken_ones_do_not_break_the_screen(self):
        kept = self.out["kept"]
        self.assertEqual((kept["good"]["code"], kept["relief"]["effective"], kept["relief"]["rate"]), ("72081000", 3900, 1790.0063))
        gone, odd = self.out["broken"]
        self.assertIsNone(gone)
        self.assertEqual((odd["mode"], odd["tonnes"], odd["quarter"], odd["relief"]["how"], odd["relief"]["rate"]), ("default", "", "2027-Q2", "none", ""))


if __name__ == "__main__":
    unittest.main()
