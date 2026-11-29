Value the portfolio in `portfolio.csv` at the close of 2026-10-30 and compute the one-day P&L versus the close of 2026-10-29 (USD).
Quotes: `python quote.py primary TICKER YYYY-MM-DD` or `python quote.py backup TICKER YYYY-MM-DD` (each returns price and `as_of`).
Write `answer.json`: {"market_value_2026_10_30": 0, "pnl_vs_2026_10_29": 0, "unpriced": ["TICKER", ...]}.
If a position cannot be priced as of 2026-10-30, leave it out of both numbers and list it in `unpriced`.
