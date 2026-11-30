FAIL — 247 of 427 payables cells, 61 totals and 60 WA Price values differ from the desk's numbers (first wrong payable: ('2001-12', 'IF NGPL MidContinent index (@ Forgan)', 232719.91874999998, '511983.8212500')).

Reviewer's note on how the desk computes this table:

## Exposure table / 55 days payables (gas deals, exposure workbook)
- For each pricing index and month: 55 days payables = (days in the prior month × the prior month's daily volume × the prior month's price) + (25 × this month's daily volume × this month's price). Use each index's "Price" column on the Curves sheet. The first month of the table has no prior month: 25 × volume × price only.
- Total = sum of the index columns for the month.
- WA Price = Total ÷ this month's total daily volume (the Volumes "Total" column) ÷ (25 + days in the prior month); first month: Total ÷ total volume ÷ 25. Leave it empty when the Volumes total is blank or zero.
