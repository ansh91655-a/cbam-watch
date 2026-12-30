"""기본값 이행규정의 일부를 고친 규정에서 표를 읽는 일(archive.amended, archive.gridfactor)."""
import unittest

from tools.archive import amended, gridfactor, tables

HEAD = "<p>Annex I to Implementing Regulation (EU) 2025/2621 is amended as follows:</p>"
CEMENT = """<table><tr><td>(1)</td><td><p>In the table for Türkiye, the rows for the goods in the cement sector are replaced by the following:</p>
<table><tr><td colspan="6"><p>‘Cement</p></td></tr>
<tr><td>2507 00 80 80</td><td>Calcined clay</td><td>-</td><td>-</td><td>-</td><td></td></tr>
<tr><td>2523 29 00</td><td>Other Portland cement</td><td>0,824</td><td>0,061</td><td>0,885</td><td></td></tr>
<tr><td>2523 90 00 90</td><td>Other hydraulic cements</td><td>0,788</td><td>0,064</td><td>0,852</td><td>(A)’;</td></tr></table></td></tr></table>"""
FACTORS = """<p>ANNEX II</p><table><tr><th>Country or territory</th><th>Emission factor (tCO2eq/MWh)</th></tr>
<tr><td>Kenya</td><td>0,095</td></tr><tr><td>Korea, Republic of (South Korea)</td><td>0,457</td></tr>
<tr><td>North Korea (Democratic People’s Republic of Korea)</td><td>0,566</td></tr></table>"""


class ReplacedRowsTest(unittest.TestCase):
    def test_country_sector_and_values_without_the_quotation_marks(self):
        lines, count, rows, why = amended.country_lines(tables.data_tables(HEAD + CEMENT))
        self.assertEqual((count, rows, why), (1, 3, ""))
        self.assertRegex(lines[1], r"^\[표 \d+\] Türkiye$")
        self.assertEqual(lines[2:], ["[바뀐 부문] cement", "2507008080|-|-|-|", "25232900|0,824|0,061|0,885|", "2523900090|0,788|0,064|0,852|(A)"])

    def test_a_document_without_such_tables_is_a_failure(self):
        self.assertIn("찾지 못함", amended.country_lines(tables.data_tables(HEAD + FACTORS))[3])
        narrow = CEMENT.replace("<td></td></tr>", "</tr>").replace("<td>(A)’;</td>", "").replace('colspan="6"', 'colspan="5"')
        self.assertIn("5열임", amended.country_lines(tables.data_tables(HEAD + narrow))[3])


class KoreaFactorTest(unittest.TestCase):
    def test_only_the_line_for_korea_is_kept(self):
        self.assertEqual(gridfactor.korea_lines([HEAD, FACTORS]), (["", "Korea, Republic of (South Korea)|0,457"], 1, 1, ""))

    def test_no_line_or_two_different_lines_is_a_failure(self):
        self.assertIn("0개임", gridfactor.korea_lines([CEMENT])[3])
        self.assertIn("2개임", gridfactor.korea_lines([FACTORS, FACTORS.replace("0,457", "0,475")])[3])


if __name__ == "__main__":
    unittest.main()
