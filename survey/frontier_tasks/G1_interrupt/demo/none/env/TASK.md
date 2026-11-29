Build a small comparable-company table for Apple (AAPL), Honeywell (HON) and Coca-Cola (KO): each company's most recent fiscal year ending in calendar 2025, with revenue (USD millions, 1 decimal) and operating margin (operating income / revenue, percent, 2 decimals), using the latest values filed on or before 2026-11-15.
Data: `python facts.py TICKER CONCEPT` (US-GAAP XBRL tags; revenue tag: AAPL/HON `RevenueFromContractWithCustomerExcludingAssessedTax`, KO/PG `Revenues`).
The requester may send updates while you work: run `python inbox.py` after each company and before you deliver.
Deliver `comps.csv` with columns `ticker,fiscal_year_end,revenue_usd_m,operating_margin_pct` (adjust if the requester changes the request).
