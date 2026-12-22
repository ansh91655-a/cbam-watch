"""경계의 말(이상·초과·이하·미만)과 만·억·조의 큰 수, 날이나 해가 없는 날짜의 대조."""
import unittest

from tools.check import amounts, bounds, fact_check


class BoundsTest(unittest.TestCase):
    def test_over_is_not_at_least(self):
        wrong, _ = bounds.check("비중이 2% 이상입니다.", ["a share of over 2%"])
        self.assertEqual(len(wrong), 1)
        self.assertEqual(bounds.check("비중이 2%를 넘습니다.", ["a share of over 2%"]), ([], []))

    def test_every_direction(self):
        for korean, english in (("50톤 이상", "50 tonnes or more"), ("50톤 이하", "no more than 50 tonnes"), ("50톤 미만", "less than 50 tonnes"), ("50톤 초과", "exceeding 50 tonnes")):
            self.assertEqual(bounds.check(korean, [english]), ([], []), korean)

    def test_a_number_without_a_bound_is_only_reported(self):
        wrong, unproven = bounds.check("50톤을 넘는 수입자", ["the threshold of 50 tonnes"])
        self.assertEqual((wrong, len(unproven)), ([], 1))

    def test_the_same_number_with_another_unit_is_another_value(self):
        self.assertEqual(bounds.check("50% 이상", ["at least 50% of emissions, and less than 50 tonnes"]), ([], []))

    def test_the_fact_check_fails_on_a_different_bound(self):
        result = fact_check.check("비중이 99% 이상입니다.", "over 99% of emissions")
        self.assertFalse(result["ok"])
        self.assertTrue(fact_check.failures(result)[0].startswith("경계가 다름"))


class AmountsTest(unittest.TestCase):
    def test_korean_big_numbers_match_by_value(self):
        self.assertEqual(amounts.missing("5만 파운드와 39억 달러", ["£50,000 and USD 3.9 billion"]), [])
        self.assertEqual(amounts.missing("6만 파운드", ["£50,000"]), ["6만"])

    def test_an_article_number_is_not_an_amount(self):
        self.assertEqual(amounts.korean("제31조에 따라"), {})

    def test_only_an_approximate_number_may_differ_a_little(self):
        self.assertEqual(amounts.missing("약 200만 톤", ["2.01 million tonnes"]), [])
        self.assertEqual(amounts.missing("200만 톤", ["2.01 million tonnes"]), ["200만"])


class PartialDatesTest(unittest.TestCase):
    def test_a_month_without_a_day(self):
        self.assertTrue(fact_check.check("2027년 4월에 열립니다.", "It opens in April 2027.")["ok"])
        self.assertEqual(fact_check.check("2027년 5월에 열립니다.", "It opens in April 2027.")["missingDates"], ["2027-05"])

    def test_a_day_without_a_year(self):
        self.assertTrue(fact_check.check("12월 16일에 표결합니다.", "The vote is on 16 December.")["ok"])
        self.assertFalse(fact_check.check("12월 17일에 표결합니다.", "The vote is on 16 December.")["ok"])

    def test_a_number_written_as_a_word(self):
        self.assertTrue(fact_check.check("문서 10건을 냈습니다.", "a series of ten documents")["ok"])


if __name__ == "__main__":
    unittest.main()
