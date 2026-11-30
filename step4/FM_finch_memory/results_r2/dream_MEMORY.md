# Spreadsheet desk conventions

Use the current task and workbook to locate the inputs, output ranges, and requested exports. The formulas below reproduce the desk-reviewed results for the Huber gas exposure and NPW credit-cost tasks. Use the current file's dates, volumes, curves, and nominal dollars.

## Huber gas exposure and 55 Days Payables

Match `Volumes` and `Curves` by delivery month and pricing index. Volumes are contracted daily quantities in MMBtu/day. Use each index's final `Price` series (CSV header `<index> | Price`), which already reflects its pricing adjustments. A blank contracted volume contributes zero. Check for a missing price wherever a leg of the calculation has nonzero volume.

For output month (t) and each index (j):

- Current leg = 25 × current daily volume × current price.
- Prior leg = **calendar days in the immediately preceding month** × prior daily volume × prior price. Use zero for the prior leg on the opening row of this schedule.
- The index cell contains the sum of those two legs in dollars. These seven index cells are the payables calculation. The “55 days” label describes the convention, whose actual day factor varies with the prior calendar month.
- **Total** = sum of the index cells.
- **WA Price** = Total ÷ [(25 + prior-leg days) × **sum of current-month daily volumes**]. The opening row uses 25 days. Use the current-month volume even when a contract rolls on or off and the numerator includes different prior-month volumes. Leave WA Price blank when the denominator is zero.

Verify the opening row, a row following February, and at least one volume rollover. A contract that ends can still contribute prior-month dollars on the next row despite having zero current volume. For a small check, with one index at 10 MMBtu/day and $2 in a 31-day opening month, the opening total is $500 and WA Price is $2. If the next month has 20 MMBtu/day at $3, the next total is $2,120 and WA Price is $2,120 ÷ (56 × 20).

In the reviewed template the exposure headers were in row 5, index cells in C:I, and monthly rows in 6:66. Append `Total` and `WA Price` in the workbook. The requested CSV used `month,<exact workbook index headers in order>,Total,WA_Price`, with YYYY-MM months and empty undefined WA Price. Ordinary calendar-month exposure and a flat 55×current daily cost both miss the payables convention.

## NPW Total Cost of Credit

Use the monthly **Nominal Dollars** in the Replacement Cost pivot's **Grand Total row** as supplied. In the reviewed template the month headers were E4:AC4, monthly dollars were E85:AC85, and AD85 was the across-month grand total. The CSV's first field was the Excel row number, so Excel column E was CSV field 6 (one-based). Use the monthly headers to bound the range and preserve the opening month's supplied nominal value, including any proration already reflected there.

For month (i), starting at (i=0) in the first month:

| Workbook row in reviewed template | Desk calculation |
| --- | --- |
| 87 · Margin Requirement – Fixed NYMEX | `margin[i] = 0.50 * nominal[i]` |
| 89 · Cumulative Margin Required | `cumulative_margin[i] = sum(margin[i:]) + margin[i]` |
| 90 · Monthly Cost of Capital – NPW | `monthly_cost[i] = cumulative_margin[i] * 0.25 / 12` |
| 91 · Present Value of Monthly Cost | `pv[i] = monthly_cost[i] / (1 + 0.03 / 12)^i` |
| 92 · Total Cost of Credit to NPW | Sum the monthly PVs |

Cumulative margin looks forward through the last month and counts the current month twice. Check that the last cumulative margin equals twice the last margin and that first-month PV equals first-month monthly cost. The discount exponent is elapsed months from the opening header (0, 1, … on a consecutive schedule). Both annual rates are divided by 12.

The reviewed layout put rates in D87, D90, and D91 and the total in E92. For example, the opening cumulative formula was `=SUM(E87:$AC87)+E87`, filled right. The requested JSON used `months` (YYYY-MM), `margin`, `cumulative_margin`, `monthly_cost`, `pv` (aligned monthly lists), and numeric `total_cost_of_credit`.

## Workbook and export checks

Work from the supplied workbook when available. Use its labels, dates, and existing layout to map cells, add linked formulas in the requested area, and preserve existing sheets and pivot data. The CSV input copies are useful for checking source alignment and independently computing values. Keep full precision through intermediate calculations and use formatting for displayed rounding. Reopen the saved workbook, check its formulas and evaluated values, and compare the values, date order, headers, and row counts against the requested exports. If your writer cannot evaluate formulas, use an appropriate calculation engine or write verified formula caches when the workbook needs to expose saved values.
