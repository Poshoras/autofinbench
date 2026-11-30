# Spreadsheet desk memory

Use the current task to identify the workbook, reporting period, cells, rates, and export contract. The formulas below capture the desk conventions for two recurring analyses. Map them to the actual workbook before writing formulas.

## Gas price exposure and 55 days payables

- Join Exposure, Volumes, and Curves by calendar month and pricing index. Inspect grouped curve headers and select each index's **Price** field. Volumes are contracted daily quantities in MMBtu/d. Use actual calendar days in the prior month, including leap days.
- For each index, compute `25 × current daily volume × current price + prior calendar month's days × prior daily volume × prior price`. Use the prior month's volume **and** price in the prior term. The first month of the requested table has only the current 25-day term.
- **Total** is the sum of that month's index payables. **WA Price** is `Total / (Volumes sheet's Total for the current month × payable days)`, where payable days are 25 for the first table month and 25 plus the prior month's day count thereafter. Use the supplied Volumes Total directly. Leave WA Price blank if that total is blank or zero, including when a prior payable still contributes to Total.
- Check at least the first row, a month where the volume or price changes, and an index that drops to zero while it still has prior-month payables. For example, if January has 10/day at $2 and February has 20/day at $3, January starts at $500 and February is `31 × 10 × 2 + 25 × 20 × 3 = $2,120`. If February's Volumes Total is 20/day, February WA Price is `2120 / (20 × 56)`.
- For the standard CSV, use `month,<index headings verbatim in Exposure order>,Total,WA_Price` with one row per month in YYYY-MM format and an empty field for undefined WA Price. The workbook label is **WA Price**.

## Cost of credit below the Replacement Cost pivot

- Read the monthly Nominal Dollars from the pivot's **Grand Total** row under the month headers. Exclude the all-month Grand Total column. In a sheet CSV with an Excel row-number field, locate rows by that field because omitted worksheet rows can shift physical CSV lines.
- For the standard rates, calculate these series in chronological order:
  - Margin Requirement – Fixed NYMEX = `0.50 × nominal dollars`.
  - Cumulative Margin Required = `2 × current month's margin + sum of all strictly later margins`. The last month's balance is twice its margin. Equivalently, add the current margin to the suffix sum starting at that month.
  - Monthly Cost of Capital – NPW = `cumulative margin × (0.25 / 12)`.
  - Monthly PV = `monthly cost / (1 + 0.03 / 12)^i`, with `i = 0` for the first month and increasing by one each month for a consecutive monthly series. This is the verified desk convention for the 3% APR. The first month's PV equals its monthly cost.
  - Total Cost of Credit to NPW = sum of all monthly PVs.
- Inspect the rows below the pivot before inserting anything. A workbook can already contain the requested formulas and cached results. If they match an independent calculation across the full period, copying the workbook to the requested output name preserves the pivot and its cache.
- For the standard JSON, write `months` (YYYY-MM strings) and `margin`, `cumulative_margin`, `monthly_cost`, and `pv` (numeric arrays in the same month order), plus numeric `total_cost_of_credit`.

## Workbook and export checks

- Inspect actual headers, dates, existing formulas, and blank cells. Cross-check source cells against any supplied CSV. Use month/index keys or verify each positional mapping. Confirm period endpoints, month count, order, and uniqueness.
- Keep source files intact and preserve unrelated workbook content, especially pivot definitions, relationships, and caches. If spreadsheet tooling is unavailable, XLSX is a ZIP of XML parts. Resolve sheet names through workbook relationships, handle inline strings and shared strings when present, and check the workbook's date system before decoding Excel serials. For a targeted XML edit, retain the other archive members.
- Check that written formulas, saved values, and the requested export agree. A formula-writing library may leave cached values empty, so verify the saved file in the way the recipient will read it and provide calculated values where needed. Keep calculation precision through the export and use cell formatting for display rounding.
- Recompute from original inputs and the desk rules in a separate check, including boundary cases. Workbook-to-export agreement alone can reproduce the same wrong assumption in both files.
