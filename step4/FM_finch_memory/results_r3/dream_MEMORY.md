# Spreadsheet desk conventions

Use these conventions when a task calls for the desk’s gas 55-day payables or NPW cost of credit. The formulas below reproduce every value in the respective reviewer-corrected exports. Follow any explicit overrides in the current task and locate the corresponding input ranges in the current workbook.

## Gas exposure and 55-day payables

Join the Exposure rows to **Volumes** and **Curves** by calendar month and pricing index. Volumes are contracted daily rates in MMBtu/day. Treat a blank volume in a matched row as zero. Use each index’s final **Price** from Curves (the CSV field named `<index> | Price`). It already incorporates the curve adjustments. A missing month or a missing price for a nonzero position calls for investigation.

For month (t) and index (j), compute daily dollars as `daily[t,j] = volume[t,j] * price[t,j]`. Then compute the table as follows.

- Each index cell is `25 * daily[t,j] + prior_days * daily[t-1,j]`, where `prior_days` is the actual number of calendar days in the preceding month, including leap days. The first table row has only the 25-day current leg, with `prior_days = 0`.
- **Total** is the sum of the index payables on that row. The “55 days” convention uses 25 days at current rates and a full preceding calendar month at that month’s own rates. For example, after a 31-day month the window contains 56 days. A contract that drops to zero this month can still have a payable from the prior month.
- **WA Price** is `Total / ((25 + prior_days) * sum(current daily volumes))`. Use current volumes for the entire denominator, even when volumes change across months. Return blank if the denominator is zero. A conventional blended-volume denominator gives different results on rollover months.

For a small check, suppose the previous month had 31 days at 10 units/day and $2/unit, and the current month has 5 units/day at $3/unit. The current payable is `31*10*2 + 25*5*3 = 995`. WA Price is `995/(56*5)`. If the previous month were itself the opening row, its payable would be `25*10*2 = 500`.

The seven index cells in the original Exposure template (C:I) hold these payables directly. Append **Total** and **WA Price** to the table. In `exposure.csv`, keep the header `month,<exact index headings in workbook order>,Total,WA_Price`, use YYYY-MM dates, and leave undefined WA prices empty. Check the opening row, a row after February, and rows where volumes fall or an index stops trading.

## NPW cost of credit

Read the monthly **Nominal Dollars** from the **Grand Total row of the Nominal Dollars pivot** on Replacement Cost, in chronological order. In the original template that was E85:AC85 with month headers E4:AC4. The CSV’s leading Excel row-number field is metadata. The far-right Grand Total column is an across-month total. Use just the monthly columns and keep the pivot’s signed net dollars as the base. The corrected example had positive monthly totals, so it does not establish a special rule for negative totals.

For each month (t) starting at zero, with the final month (T):

1. `margin[t] = 0.50 * nominal_dollars[t]`.
2. `cumulative_margin[t] = margin[t] + SUM(margin[t:T inclusive])`. This is a forward sum that counts the current margin twice. In Excel, add the current margin cell to a SUM running from that cell through the anchored last margin cell. The final column is twice its own margin.
3. `monthly_cost[t] = cumulative_margin[t] * (0.25 / 12)`. The annual cost of capital is 25%, prorated monthly.
4. `pv[t] = monthly_cost[t] / (1 + 0.03 / 12)^t`. Use 3% annual discounting divided by 12 with monthly compounding. The opening month is undiscounted.
5. `total_cost_of_credit = SUM(pv)`. With Excel NPV, add the opening cash flow separately and pass only the remaining months to NPV.

For a two-month check with Nominal Dollars of 200 and 100, margin is 100 and 50, cumulative margin is 250 and 100, and PV is `250/48` and `(100/48)/1.0025`. Keep full precision through the calculations.

Add the calculation rows below the pivot. In `answer.json`, use `months` (YYYY-MM) and numeric arrays `margin`, `cumulative_margin`, `monthly_cost`, and `pv`, all in the same month order. Write `total_cost_of_credit` as a number.

## Workbook and export checks

- Save the workbook under the requested output name and produce the requested CSV or JSON alongside it. Reopen both saved artifacts and check the date coverage, column order, and workbook/export agreement. Check the math independently against the rules above, since two artifacts generated from the same wrong formula can agree.
- Use workbook formulas linked to the source cells where practical. Preserve existing sheets and pivot tables. Check how formula results will be available to workbook readers, especially if the template uses manual calculation.
- If spreadsheet tooling is unavailable and the task restricts you to local files, Python’s standard library can read CSVs and inspect or patch XLSX packages. Resolve the sheet XML via workbook relationships, check the date system and cell types, and preserve workbook parts outside the intended edit, including pivot relationships and caches. When writing formulas directly into the XML, include consistent cached values for readers that do not recalculate.
