Update the quarterly model in `model.csv` (your previous version; absent at step 1) with the new filing `new_filing.csv` (10-Q filed 2024-05-02).
Columns: quarter_end, revenue_usd_m, ocf_usd_m, ttm_revenue_usd_m, ttm_ocf_usd_m (USD millions, 1 decimal; TTM only when 4 quarters exist).
Rules: revenue and operating cash flow are for the 3-month quarter. Cash flows in 10-Qs are year-to-date: de-cumulate. Q4 = annual (10-K) minus nine-month YTD.
Show every quarter at its latest presentation: if a newer filing restates an earlier period, update that row (and dependent TTM figures). Keep at most the 12 most recent quarters. You may keep working files in `notes/`; the harness carries `notes/` and `model.csv` to the next step.
At step 1 you also get `history_2023_filings.csv` (all 2023 filings) to build the first model. Use only the files you have been given.
