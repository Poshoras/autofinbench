"""Bank reconciliation check.
rec.json = {"outstanding_checks": ["CHK-..."], "deposits_in_transit": ["DEP-..."]}
Passes when: bank closing + deposits in transit - outstanding checks == book closing (ledger + journal.csv),
and every listed item exists in the ledger and is absent from the bank statement."""
import csv, json, sys
bal = json.load(open('balances.json')); rec = json.load(open('rec.json'))
bank = list(csv.DictReader(open('bank_statement_oct.csv'))); led = list(csv.DictReader(open('cash_ledger_oct.csv')))
je = list(csv.DictReader(open('journal.csv')))
bank_refs = {r['ref'] for r in bank}; led_by = {r['ref']: float(r['amount']) for r in led}
for k in ('outstanding_checks', 'deposits_in_transit'):
    for ref in rec.get(k, []):
        if ref not in led_by or ref in bank_refs: sys.exit(f'FAIL: {ref} is not a valid {k} item')
bank_close = bal['opening_balance_bank'] + sum(float(r['amount']) for r in bank)
book_close = bal['opening_balance_book'] + sum(float(r['amount']) for r in led) + sum(float(r['amount']) for r in je)
adj_bank = bank_close + sum(led_by[r] for r in rec.get('deposits_in_transit', [])) + sum(led_by[r] for r in rec.get('outstanding_checks', []))
diff = round(adj_bank - book_close, 2)
print(f'adjusted bank {adj_bank:,.2f}  book {book_close:,.2f}  difference {diff:,.2f}')
sys.exit(0 if abs(diff) < 0.005 else 1)
