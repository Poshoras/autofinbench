# Export notes (from the systems team)
- NA export: US date format; `doc_type` INV = invoice, CN = credit note (already negative).
- EMEA export: German locale system. `Belegart` RE = invoice, GS = credit note (already negative). Decimal comma. The November re-export accidentally appended some invoices a second time; an invoice number is unique.
- APAC export: amounts are in **thousands** of JPY; `kind` = sale / return (returns already negative).
- Intercompany customers start with `IC-`; group revenue excludes them.
- Convert at the monthly average rate of the invoice month.
