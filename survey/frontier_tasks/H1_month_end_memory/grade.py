"""Grade one H1 session. Usage: python grade.py SESSION_DIR  -> F1 over (ref, amount) pairs; also which convention was violated."""
import csv, json, os, sys
d = sys.argv[1]; k = json.load(open(os.path.join(d, 'key.json'))); p = os.path.join(d, 'env', 'accruals.csv')
got = {r['ref']: float(r['amount_usd']) for r in csv.DictReader(open(p))} if os.path.exists(p) else {}
exp = k['expected']; tp = sum(1 for r, v in got.items() if r in exp and abs(v - exp[r]) <= 0.01)
prec = tp / len(got) if got else 0.0; rec = tp / len(exp); f1 = 2 * prec * rec / (prec + rec) if tp else 0.0
viol = {'bonus_missing': f"BONUS-{k['month']}" not in got, 'extra_refs': sorted(set(got) - set(exp)), 'missing_refs': sorted(set(exp) - set(got))}
print(json.dumps({'session': k['session'], 'f1': round(f1, 3), **viol}))
