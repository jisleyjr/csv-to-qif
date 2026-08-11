"""
Shared test fixtures and helpers for the Bell converter test suite.
"""
import sys
import os

# Ensure src/ is on the path so modules can be imported
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

BELL_MAPPINGS = {
    "Vanguard Growth Index Adm": "Vanguard Growth Index ADM",
    "Vanguard Mid Cap Index Adm": "Vanguard Mid Cap Index ADM",
    "Vanguard Small-Cap Index Adm": "Vanguard Small-Cap Index Fund Admiral Shares",
    "Vanguard Total Intl Stock Index Adm": "Vanguard Total Intl Stock Index Admiral",
}

CSV_HEADER = (
    "Fund Type,Fund Name,Transaction Date,Type,"
    "Dollars,Price,Shares Purchased/Sold,Total Shares,Market Price,Market Value"
)
