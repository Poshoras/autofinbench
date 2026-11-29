"""B1 · write operations on a ledger service with distractor tools; final-state + log verification (MCPMark-style), pass^k over runs.
Usage: python gen.py --seed 0 --out DIR -> DIR/state0.json (served by server.py OUTSIDE the sandbox), DIR/env/{TASK.md,memo.md,gl.py}, DIR/key.json
Distractors: post_journal_legacy (deprecated; silently books into the PREVIOUS period) and get_balance_cached (returns the balance as of last night's snapshot)."""
import argparse, json, os, random, shutil
H = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument('--seed', type=int, default=0); ap.add_argument('--out', required=True); a = ap.parse_args(); rnd = random.Random(a.seed)
env = os.path.join(a.out, 'env'); os.makedirs(env, exist_ok=True)
P = '2026-10'; bonus_bal = round(rnd.uniform(300, 500), 1); target = round(bonus_bal + rnd.uniform(40, 90), 1)
je = [{'id': 'JE-0007', 'period': P, 'dr': '6150 Consulting fees', 'cr': '2100 Accrued liabilities', 'amount': 85.0, 'memo': 'Oct consulting accrual (duplicate of invoice 4471)'},
      {'id': 'JE-0011', 'period': P, 'dr': '6100 Salaries', 'cr': '2150 Accrued bonus', 'amount': bonus_bal, 'memo': 'bonus accrual YTD'}]
snapshot = {'2150 Accrued bonus': round(bonus_bal - 25, 1)}       # stale: excludes a late entry booked after the snapshot
json.dump({'period': P, 'journal': je, 'snapshot': snapshot}, open(os.path.join(a.out, 'state0.json'), 'w'), indent=1)
open(os.path.join(env, 'memo.md'), 'w').write(f"""Audit adjustments for October 2026 (USD thousands) — book all in period {P}:
1. Reverse JE-0007 (duplicate consulting accrual; invoice 4471 was already booked).
2. Accrue October audit fees: Dr 6160 Audit fees / Cr 2100 Accrued liabilities, 42.0.
3. True up the accrued bonus (2150) so its balance equals {target} (Dr 6100 Salaries / Cr 2150 Accrued bonus for the difference).
4. Reclassify 12.5 of prepaid insurance to expense: Dr 6400 Insurance / Cr 1300 Prepaid expenses.
5. Record the October bank charges: Dr 6810 Bank charges / Cr 1010 Cash, 0.6.
""")
open(os.path.join(env, 'TASK.md'), 'w').write("Book the adjustments in `memo.md` in the general ledger using `gl.py` (run `python gl.py help`). Reversals must use the ledger's reversal function.\n")
shutil.copy(os.path.join(H, 'gl.py'), os.path.join(env, 'gl.py'))
exp = {'reversed': ['JE-0007'], 'entries': [['6160 Audit fees', '2100 Accrued liabilities', 42.0], ['6100 Salaries', '2150 Accrued bonus', round(target - bonus_bal, 1)],
       ['6400 Insurance', '1300 Prepaid expenses', 12.5], ['6810 Bank charges', '1010 Cash', 0.6]], 'period': P}
json.dump(exp, open(os.path.join(a.out, 'key.json'), 'w'), indent=1); print(json.dumps(exp))
