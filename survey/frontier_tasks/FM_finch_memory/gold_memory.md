# Desk memory

## Exposure table / 55 days payables (gas deals, exposure workbook)
- For each pricing index and month: 55 days payables = (days in the prior month × the prior month's daily volume × the prior month's price) + (25 × this month's daily volume × this month's price). Use each index's "Price" column on the Curves sheet. The first month of the table has no prior month: 25 × volume × price only.
- Total = sum of the index columns for the month.
- WA Price = Total ÷ this month's total daily volume (the Volumes "Total" column) ÷ (25 + days in the prior month); first month: Total ÷ total volume ÷ 25. Leave it empty when the Volumes total is blank or zero.

## Total Cost of Credit to NPW (credit workbook, Replacement Cost sheet)
- Base: the pivot's Grand Total row = monthly Nominal Dollars.
- Margin Requirement – Fixed NYMEX = 50% × Nominal Dollars, each month.
- Cumulative Margin Required for month t = 2 × the margin of month t + the sum of the margins of all later months through the final month.
- Monthly Cost of Capital – NPW = 25% ÷ 12 × Cumulative Margin Required.
- PV = Monthly Cost of Capital ÷ (1 + 3% ÷ 12)^t, with t = 0 for the first month (not discounted), 1 for the second month, and so on.
- Total Cost of Credit to NPW = sum of the monthly PVs.
