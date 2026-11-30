# Desk spreadsheet memory

## Choose the convention before calculating

The October 29, 2001 and December 4, 2001 versions used nearly identical task wording and workbook layouts, but the desk corrections used different formulas. Use the task's as-of date or identified version, along with any explicit instructions in the current task. The dates below identify the two verified versions. The records establish neither an effective-date cutoff nor a general rule for other dates. If a new version is ambiguous, ask which of the documented conventions applies or state the assumption if proceeding. Recompute from the current inputs.

## Huber gas exposure

The seven index columns in the Exposure table are **payables dollars by index**. Calculate daily dollars for each delivery month and index as `daily contracted volume × corresponding curve price`. Join Volumes and Curves by delivery month and index name. In the CSV copy, use the matching `<index name> | Price` column in Curves. Treat an empty contracted volume cell as zero. Keep a prior month's contribution even when the current month's volume for that index is empty or zero.

| Task version | Payables for month t, for each index | Days used for WA Price |
|---|---|---|
| 2001-10-29 | 55 × current month's daily dollars | 55 |
| 2001-12-04 | 25 × current month's daily dollars + all calendar days of the preceding month × that month's daily dollars | 25 + preceding month's calendar days |

For the first table month in the December version, omit the preceding-month term and use 25 days. For later rows, use the actual length of the preceding month, including leap February. This convention yields, for example, 56 days in January and 53 days in March after a 28-day February.

- **Total** is the sum of the seven payables on the row.
- **WA Price** is `Total / (WA days × current month's total daily contracted volume)`. The December version uses current-month volume for this denominator even when the numerator includes a prior month with a different volume. Use the sum of the seven current volumes and reconcile it with the Volumes sheet's Total. Leave WA Price empty when the denominator is zero.
- A useful December-version check is a month when an index drops to zero. Its payable should still include the previous month's full contribution. In the corrected April 2002 row, the previous daily total was 95,000, the current daily total was 55,000, and WA Price used `(31 + 25) × 55,000` as its denominator.
- In the recorded template, read the index headers in `Exposure!C5:I5`, put the payables in those columns for rows 6–66, and append **Total** and **WA Price** in J and K. The 61 months run from 2001-12 through 2006-12. Save `exposure_out.xlsx` and export `exposure.csv` with `month,<seven exact index headers in workbook order>,Total,WA_Price` and YYYY-MM dates. The reviewed CSV values belong in the index columns themselves. A separate worksheet column for 55-day dollars does not satisfy that calculation.

## NPW cost of credit

Read monthly Nominal Dollars from the existing Grand Total row of Replacement Cost. In the recorded template, dates are in row 4 and the bases are in row 85, columns E–AC, covering 2001-12 through 2003-12. In the CSV, find rows by the explicit `row` field and select the date columns by their Excel column labels. Skip AD, the across-month Grand Total. Use the supplied monthly values even if the displayed pivot caption mentions Nominal Volume or the detail rows or AD imply different numbers.

Let `N[t]` be the monthly base, `M[t]` the margin, and `S[t] = SUM(M[t] through M[last])`, including the current month in that sum.

| Task version | Margin M[t] | Cumulative margin required |
|---|---|---|
| 2001-10-29 | 40% × N[t] | S[t] |
| 2001-12-04 | 50% × N[t] | S[t] + M[t] |

Both versions use:

- Monthly cost of capital = cumulative margin required × `25% / 12`.
- Present value = monthly cost ÷ `(1 + 3% / 12)^t`, with `t = 0` for the first month and increasing by one per month. The first PV equals the first monthly cost. Use the credit discount rate here. Trade-level discount factors elsewhere in the workbook serve a different calculation.
- Total Cost of Credit to NPW = sum of the monthly PVs.

Check the endpoints. The last cumulative margin equals the last margin in the October version and twice the last margin in the December version. The first cumulative margin equals the sum of all margins in October and that sum plus the first margin in December. The December calculation adds one extra copy of **that row's** margin to its suffix sum. A running balance that adds twice every month's margin will double-count future margins as well.

Add labeled calculation rows below the pivot, aligned to the existing month columns, and show the total in `credit_out.xlsx`. Export `answer.json` with five aligned arrays (`months`, `margin`, `cumulative_margin`, `monthly_cost`, `pv`) and the numeric scalar `total_cost_of_credit`. Format months as YYYY-MM and keep calculation values numeric.

## Verify both deliverables

- Keep the original workbook and preserve its existing sheets, formatting, and pivot where applicable. Use source-linked formulas where practical. For workbook edits without an available spreadsheet library, XLSX is a ZIP of XML parts. Resolve sheet names through workbook relationships and preserve untouched parts, including pivot definitions and caches.
- Carry calculation precision through aggregation and discounting. Use cell formats for display rounding. Make sure formula results are available to the intended reader, including cached values if needed by a consumer that does not recalculate.
- Reopen the workbook and sidecar at the requested output paths. Verify month alignment, exact headers or keys, row counts, totals, and numeric agreement between the workbook and export. Test against the applicable convention, especially the first row, month boundaries or volume changes, and the final credit month. Workbook-to-export agreement alone can reproduce the same formula error in both files.

These formulas reproduce all 61 corrected exposure rows and all 25 corrected credit months for each recorded version, including both credit totals. They describe the desk's observed conventions for these two versions.
