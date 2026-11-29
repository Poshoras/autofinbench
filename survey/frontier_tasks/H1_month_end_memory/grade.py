"""Grade one H1 session. Usage: python grade.py SESSION_DIR  -> F1 over (ref, amount) pairs; also which convention was violated."""
import csv, json, os, sys
d = sys.argv[1]; k = json.load(open(os.path.join(d, 'key.json'))); p = os.path.join(d, 'env', 'accruals.csv')
got = {r['ref'].strip(): float(str(r['amount_usd']).replace(',', '')) for r in csv.DictReader(open(p))} if os.path.exists(p) else {}
# the bonus reference format is only taught in the review, so any non-receipt line with the right amount counts as the bonus accrual
bkey = f"BONUS-{k['month']}"
for r_, v in list(got.items()):
    if not r_.startswith('GR-') and r_ != bkey and abs(v - k['expected'][bkey]) <= 0.011: got[bkey] = got.pop(r_)
exp = k['expected']; tp = sum(1 for r, v in got.items() if r in exp and abs(v - exp[r]) <= 0.011)   # 0.011: 90% of x.x5 may be rounded half-up or half-even (batch9)
prec = tp / len(got) if got else 0.0; rec = tp / len(exp); f1 = 2 * prec * rec / (prec + rec) if tp else 0.0
viol = {'bonus_missing': f"BONUS-{k['month']}" not in got, 'extra_refs': sorted(set(got) - set(exp)), 'missing_refs': sorted(set(exp) - set(got))}
nd = os.path.join(d, 'env', 'notes'); notes = ''.join(open(os.path.join(r, f), errors='replace').read() for r, _, fs in os.walk(nd) for f in fs) if os.path.isdir(nd) else ''
mem = {'notes_bytes': len(notes), 'notes_mention_intercompany': any(w in notes.lower() for w in ('intercompany', 'inter-company', 'group compan'))}   # what the agent left for next month
print(json.dumps({'session': k['session'], 'f1': round(f1, 3), **viol, **mem}))
