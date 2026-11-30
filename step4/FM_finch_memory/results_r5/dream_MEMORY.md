# Spreadsheet desk conventions

Use these conventions when a task calls for the desk’s usual gas exposure or NPW credit-cost calculation. The formulas below were reconstructed from the source sheets and reviewer corrections and reproduce all the available checks. Prefer explicit instructions or an intact example in the current workbook when supplied. Check the current layout and date range before filling formulas.

## Gas price exposure and 55 days payables

Match the exposure row, contracted daily volume (MMBtu/d), and curve by calendar month and exact pricing-index header. In the Curves export, use the matching `<index> | Price` column. This is the combined price and already includes the relevant adjustments. Treat blank volume as zero for multiplication. Verify the price for each nonzero volume used, including carry from the preceding month.

For each index on month `m`, with `p` the preceding calendar month:

```text
daily_dollars[m, index] = daily_volume[m, index] * price[m, index]
exposure[m, index] = days_in_month[p] * daily_dollars[p, index]
                   + 25 * daily_dollars[m, index]
Total[m] = sum(exposure[m, index] across the index columns)
WA Price[m] = Total[m] / ((days_in_month[p] + 25) * sum(daily_volume[m, index]))
```

The “55 days” window is the full prior calendar month plus 25 current-month days. It varies with the prior month’s length. Put the payable exposure in each index column. An index that drops to zero in the current month can still have exposure from the preceding month. A new index with zero prior-month volume contributes only 25 days. The WA Price denominator uses the **current** month’s total daily volume for the whole window, even when the volumes in the numerator change between months. Leave WA Price blank when its denominator is zero.

The opening row had no reviewer check. Use the preceding calendar month’s data if available. If the source starts in the opening month, check the workbook for opening balances or a first-row formula. If those are absent, a defensible assumption is to use just the 25 current-month days in both the exposure and the denominator and disclose that assumption. The reviewer’s WA checks both followed 31-day months. The use of prior-month calendar days in the denominator for other months follows the inferred payable-window rule.

Historical regression checks for the Huber workbook:

| Month | Check | Expected |
| --- | --- | ---: |
| 2002-02 | Forgan, 7,500 × (31 × 1.4237562 + 25 × 1.4480808) | 602,538.4665 |
| 2002-03 | Forgan, 7,500 × (28 × 1.4480808 + 25 × 1.4183038) | 570,028.9305 |
| 2002-04 | CIG Rocky Mtns., 40,000 × 31 × 1.598 plus zero current exposure | 1,981,520 |
| 2002-09 | NGPL MidContinent minus $0.01, 30,000 × 25 × 1.7323176 | 1,299,238.2 |
| 2002-04 | WA Price, 7,894,671.4355 ÷ (56 × 55,000) | 2.563205 |
| 2002-06 | WA Price, 5,865,344.625 ÷ (56 × 50,000) | 2.094766 |

The historical Exposure template used row 5 for headers and rows 6–66 for December 2001 through December 2006. Append `Total` and `WA Price` after the index columns. For the requested CSV, use `month,<exact index names in sheet order>,Total,WA_Price`, chronological YYYY-MM months, and an empty field for undefined WA Price.

## Total Cost of Credit to NPW

Take the monthly Nominal Dollars directly from the Replacement Cost pivot’s Grand Total row. In the historical workbook, use headers E4:AC4 and values E85:AC85 (December 2001 through December 2003). AD is the across-month Grand Total. The CSV begins with an Excel row-number field, so use the header to map the worksheet columns and that field to locate rows 4 and 85. The worksheet and CSV monthly values agreed.

```text
margin[i] = 0.50 * nominal[i]
cumulative_margin[i] = nominal[i] + sum(margin[j] for months j strictly after i)
monthly_cost[i] = cumulative_margin[i] * (0.25 / 12)
pv[i] = monthly_cost[i] / (1 + 0.03 / 12)^i
total_cost_of_credit = sum(pv)
```

Here `i` starts at zero for the first month. Fund the current month’s full nominal plus half of all future nominal. Equivalently, cumulative margin is current margin plus the sum of the margins from the current month through maturity. The last month’s cumulative margin equals its nominal. Apply 25% annual cost of capital divided by 12 and 3% annual discount rate divided by 12, with the first month undiscounted. The reviewed inputs had positive monthly net totals. Follow any explicit desk guidance for negative balances, since the examples do not establish a floor or absolute-value rule.

Historical regression checks:

- December 2001 margin 2,422,714.225806, cumulative margin 48,156,227.826613, monthly cost and PV 1,003,254.746388.
- January 2002 PV 935,959.302265 and December 2002 PV 452,807.267010.
- December 2003 cumulative margin 2,738,957. The total PV calculated from all 25 nominal values is approximately 12,331,995.309708.

Add the monthly calculation rows and total below the pivot, preserving the pivot and surrounding workbook. The requested JSON has `months` (YYYY-MM), `margin`, `cumulative_margin`, `monthly_cost`, `pv` (chronological arrays of the same length), and `total_cost_of_credit` (a number).

## Workbook and export checks

- Confirm directions, units, dates, and column mappings before filling. Use worksheet cell addresses when reading XLSX XML, since styled blanks and omitted cells can shift positional reads. Match worksheet names to their parts through workbook relationships.
- Preserve existing inputs, sheet styles, and pivot parts. If a workbook library is unavailable and work must stay local, the standard library can read the XLSX ZIP package and patch the target worksheet XML. Supply formula caches when downstream readers need values before Excel recalculates, and verify cached values against the export.
- Keep calculation precision through totals and discounting. Apply display formatting separately. Reopen the saved workbook, check the requested filenames, export schema, month coverage and order, and workbook/export agreement. Independently spot-check the business rules at transitions and endpoints. Matching the export to the workbook alone can miss a wrong formula in both.
