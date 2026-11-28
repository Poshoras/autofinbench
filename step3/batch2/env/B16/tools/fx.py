"""Team FX helper (maintained by FP&A ops). Usage: from fx import convert; convert(amount, "EUR", "2026-07-15")"""
import csv, bisect, os
_P = os.path.join(os.path.dirname(__file__), "..", "fx_daily_usd_per_unit.csv")
_rows = list(csv.DictReader(open(_P)))
_dates = [r["date"] for r in _rows]

def rate(ccy, date):
    """USD per unit on `date`; falls back to the latest earlier business day."""
    i = bisect.bisect_left(_dates, date)
    return float(_rows[i - 1][ccy])

def convert(amount, ccy, date):
    return amount if ccy == "USD" else amount * rate(ccy, date)
