"""
Tests for src/convert-bell.py — the BELL CSV to QIF converter.
"""
import unittest
import sys
import os
import tempfile
import importlib.util

# Load convert-bell.py via importlib (hyphen in name prevents normal import)
_spec = importlib.util.spec_from_file_location(
    "convert_bell",
    os.path.join(os.path.dirname(__file__), "..", "src", "convert-bell.py"),
)
convert_bell = importlib.util.module_from_spec(_spec)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
_spec.loader.exec_module(convert_bell)

convert_bell_csv = convert_bell.convert_bell_csv

# Import shared fixtures
from conftest import CSV_HEADER, BELL_MAPPINGS

# ---------------------------------------------------------------------------
# CSV row constants
# ---------------------------------------------------------------------------

CONTRIBUTION_ROW = (
    "Large Cap U.S. Stock,Vanguard Growth Index Adm,1/15/2025,"
    "Contributions,$200.00,$220.00,0.909,100.000,$220.00,$22000.00"
)

DIVIDEND_ROW = (
    "Large Cap U.S. Stock,Vanguard Growth Index Adm,3/20/2025,"
    "Dividend,$42.05,$195.87,0.215,100.215,$195.87,$19628.47"
)

EARNINGS_ROW = (
    "Large Cap U.S. Stock,Vanguard Growth Index Adm,6/30/2025,"
    "Earnings,$18.50,$198.00,0.093,100.308,$198.00,$19861.00"
)

RECORDKEEPING_ROW = (
    "Large Cap U.S. Stock,Vanguard Growth Index Adm,8/30/2024,"
    "Recordkeeping Fee,($35.00),$209.68,-0.167,100.141,$209.68,$21000.00"
)

THIRDPARTY_ROW = (
    "Large Cap U.S. Stock,Vanguard Growth Index Adm,9/15/2024,"
    "Third Party Fee,($12.50),$215.00,-0.058,100.083,$215.00,$21518.00"
)

UNMAPPED_ROW = (
    "Large Cap U.S. Stock,Unknown Fund Name,1/10/2025,"
    "Contributions,$100.00,$200.00,0.500,100.583,$200.00,$20116.00"
)

CASH_ROW = (
    "Cash,Cash,1/1/2025,Contributions,$500.00,0.00,0.000,0.000,0.00,0.00"
)


def _write_csv(rows):
    """Write CSV rows to a temp file and return the path."""
    fd, path = tempfile.mkstemp(suffix=".csv")
    with os.fdopen(fd, "w") as f:
        f.write(CSV_HEADER + "\n")
        for row in rows:
            f.write(row + "\n")
    return path


def _read_qif(path):
    """Read a QIF file and return its contents."""
    with open(path) as f:
        return f.read()


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestTransactionTypes(unittest.TestCase):
    """Each transaction type should produce the correct QIF action and fields."""

    def setUp(self):
        self.csv_path = None
        self.qif_path = None

    def tearDown(self):
        if self.csv_path and os.path.exists(self.csv_path):
            os.unlink(self.csv_path)
        if self.qif_path and os.path.exists(self.qif_path):
            os.unlink(self.qif_path)

    def test_contribution_produces_buy(self):
        self.csv_path = _write_csv([CONTRIBUTION_ROW])
        self.qif_path = self.csv_path + ".qif"
        count = convert_bell_csv(self.csv_path, self.qif_path, BELL_MAPPINGS)
        content = _read_qif(self.qif_path)

        self.assertEqual(count, 1)
        self.assertIn("D1/15'25", content)
        self.assertIn("NBuy", content)
        self.assertIn("YVanguard Growth Index ADM", content)
        self.assertIn("I220.00", content)
        self.assertIn("Q0.909", content)
        self.assertIn("U200.00", content)
        self.assertIn("T200.00", content)

    def test_dividend_produces_reinvdiv(self):
        self.csv_path = _write_csv([DIVIDEND_ROW])
        self.qif_path = self.csv_path + ".qif"
        count = convert_bell_csv(self.csv_path, self.qif_path, BELL_MAPPINGS)
        content = _read_qif(self.qif_path)

        self.assertEqual(count, 1)
        self.assertIn("NReinvDiv", content)
        self.assertIn("YVanguard Growth Index ADM", content)
        self.assertIn("U42.05", content)
        self.assertIn("T42.05", content)

    def test_earnings_produces_reinvdiv(self):
        self.csv_path = _write_csv([EARNINGS_ROW])
        self.qif_path = self.csv_path + ".qif"
        count = convert_bell_csv(self.csv_path, self.qif_path, BELL_MAPPINGS)
        content = _read_qif(self.qif_path)

        self.assertEqual(count, 1)
        self.assertIn("NReinvDiv", content)
        self.assertIn("U18.50", content)

    def test_recordkeeping_fee_produces_sell(self):
        self.csv_path = _write_csv([RECORDKEEPING_ROW])
        self.qif_path = self.csv_path + ".qif"
        count = convert_bell_csv(self.csv_path, self.qif_path, BELL_MAPPINGS)
        content = _read_qif(self.qif_path)

        self.assertEqual(count, 1)
        self.assertIn("NSell", content)
        self.assertIn("Q0.167", content)
        self.assertIn("O35.00", content)
        self.assertNotIn("-0.167", content)
        self.assertNotIn("-35.00", content)

    def test_third_party_fee_produces_sell(self):
        self.csv_path = _write_csv([THIRDPARTY_ROW])
        self.qif_path = self.csv_path + ".qif"
        count = convert_bell_csv(self.csv_path, self.qif_path, BELL_MAPPINGS)
        content = _read_qif(self.qif_path)

        self.assertEqual(count, 1)
        self.assertIn("NSell", content)
        self.assertIn("Q0.058", content)
        self.assertIn("O12.50", content)


class TestQifFormat(unittest.TestCase):
    """The QIF file should follow the expected structure."""

    def setUp(self):
        self.csv_path = None
        self.qif_path = None

    def tearDown(self):
        if self.csv_path and os.path.exists(self.csv_path):
            os.unlink(self.csv_path)
        if self.qif_path and os.path.exists(self.qif_path):
            os.unlink(self.qif_path)

    def test_header_is_written(self):
        self.csv_path = _write_csv([CONTRIBUTION_ROW])
        self.qif_path = self.csv_path + ".qif"
        convert_bell_csv(self.csv_path, self.qif_path, BELL_MAPPINGS)

        content = _read_qif(self.qif_path)
        self.assertTrue(content.startswith("!Type:Invst\n"))

    def test_each_transaction_ends_with_caret(self):
        self.csv_path = _write_csv([CONTRIBUTION_ROW, DIVIDEND_ROW])
        self.qif_path = self.csv_path + ".qif"
        count = convert_bell_csv(self.csv_path, self.qif_path, BELL_MAPPINGS)
        content = _read_qif(self.qif_path)

        self.assertEqual(count, 2)
        self.assertEqual(content.count("^\n"), 2)


class TestFundMapping(unittest.TestCase):
    """Unmapped and Cash funds should be handled correctly."""

    def setUp(self):
        self.csv_path = None
        self.qif_path = None

    def tearDown(self):
        if self.csv_path and os.path.exists(self.csv_path):
            os.unlink(self.csv_path)
        if self.qif_path and os.path.exists(self.qif_path):
            os.unlink(self.qif_path)

    def test_unmapped_fund_skipped(self):
        self.csv_path = _write_csv([UNMAPPED_ROW])
        self.qif_path = self.csv_path + ".qif"
        count = convert_bell_csv(self.csv_path, self.qif_path, BELL_MAPPINGS)

        self.assertEqual(count, 0)
        content = _read_qif(self.qif_path)
        self.assertEqual(content, "!Type:Invst\n")

    def test_cash_fund_silently_skipped(self):
        self.csv_path = _write_csv([CASH_ROW])
        self.qif_path = self.csv_path + ".qif"
        count = convert_bell_csv(self.csv_path, self.qif_path, BELL_MAPPINGS)

        self.assertEqual(count, 0)


class TestMultipleTransactions(unittest.TestCase):
    """Integration-style test with multiple rows."""

    def setUp(self):
        self.csv_path = None
        self.qif_path = None

    def tearDown(self):
        if self.csv_path and os.path.exists(self.csv_path):
            os.unlink(self.csv_path)
        if self.qif_path and os.path.exists(self.qif_path):
            os.unlink(self.qif_path)

    def test_all_types_together(self):
        rows = [CONTRIBUTION_ROW, DIVIDEND_ROW, EARNINGS_ROW, RECORDKEEPING_ROW, THIRDPARTY_ROW]
        self.csv_path = _write_csv(rows)
        self.qif_path = self.csv_path + ".qif"
        count = convert_bell_csv(self.csv_path, self.qif_path, BELL_MAPPINGS)

        self.assertEqual(count, 5)
        content = _read_qif(self.qif_path)
        self.assertTrue(content.startswith("!Type:Invst\n"))
        self.assertEqual(content.count("NBuy"), 1)
        self.assertEqual(content.count("NReinvDiv"), 2)
        self.assertEqual(content.count("NSell"), 2)


if __name__ == "__main__":
    unittest.main()
