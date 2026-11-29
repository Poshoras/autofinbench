"""Record a ledger entry for account 1010 with its offset account.
Usage: python post_je.py DATE REF OFFSET_ACCOUNT AMOUNT "memo"
AMOUNT is the effect on cash (negative = cash out)."""
import sys, csv
d, ref, acct, amt, memo = sys.argv[1:6]
with open('journal.csv', 'a', newline='') as f: csv.writer(f).writerow([d, ref, acct, f'{float(amt):.2f}', memo])
print('posted', ref, acct, amt)
