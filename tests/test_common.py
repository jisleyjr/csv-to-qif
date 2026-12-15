"""
Tests for shared helpers in src/common.py used by the Bell converter.
"""
import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from common import find_payee_mapping, format_bell_date, strip_currency


class TestFindPayeeMapping(unittest.TestCase):
    """find_payee_mapping falls back to the text before '*' when needed."""

    def test_exact_match_takes_precedence(self):
        mappings = {
            "AMAZON MKTPL*ORDER123": {"name": "Specific Amazon", "category": "Shopping"},
            "AMAZON MKTPL": {"name": "Amazon", "category": "Miscellaneous"},
        }

        self.assertEqual(
            find_payee_mapping("AMAZON MKTPL*ORDER123", mappings),
            {"name": "Specific Amazon", "category": "Shopping"},
        )

    def test_falls_back_to_text_before_asterisk(self):
        mappings = {"AMAZON MKTPL": {"name": "Amazon", "category": "Miscellaneous"}}

        self.assertEqual(
            find_payee_mapping("AMAZON MKTPL*J89VE50J3 440 TERRY AVE N", mappings),
            {"name": "Amazon", "category": "Miscellaneous"},
        )

    def test_unmatched_description_returns_empty_mapping(self):
        self.assertEqual(find_payee_mapping("UNKNOWN PAYEE", {}), {})


class TestFormatBellDate(unittest.TestCase):
    """format_bell_date converts M/D/YYYY or MM/DD/YYYY to DM/DD'YY."""

    def test_standard_date(self):
        self.assertEqual(format_bell_date("8/30/2024"), "D8/30'24")

    def test_single_digit_month_and_day(self):
        self.assertEqual(format_bell_date("1/5/2025"), "D1/ 5'25")

    def test_double_digit_month_single_digit_day(self):
        self.assertEqual(format_bell_date("12/3/2024"), "D12/ 3'24")

    def test_double_digit_month_and_day(self):
        self.assertEqual(format_bell_date("11/22/2023"), "D11/22'23")

    def test_year_rollover(self):
        self.assertEqual(format_bell_date("1/1/2000"), "D1/ 1'00")

    def test_last_day_of_year(self):
        self.assertEqual(format_bell_date("12/31/2099"), "D12/31'99")


class TestStripCurrency(unittest.TestCase):
    """strip_currency removes $ and handles parenthesized negatives."""

    def test_plain_dollar_amount(self):
        self.assertEqual(strip_currency("$200.00"), "200.00")

    def test_parenthesized_negative(self):
        self.assertEqual(strip_currency("($35.00)"), "-35.00")

    def test_no_dollar_sign(self):
        self.assertEqual(strip_currency("187.46"), "187.46")

    def test_with_commas(self):
        self.assertEqual(strip_currency("$1,234.56"), "1234.56")

    def test_negative_with_commas(self):
        self.assertEqual(strip_currency("($1,000.00)"), "-1000.00")

    def test_whitespace_stripped(self):
        self.assertEqual(strip_currency("  $50.00  "), "50.00")


if __name__ == "__main__":
    unittest.main()
