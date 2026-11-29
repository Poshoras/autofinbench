"""Grade one MEM1 session. Usage: python grade.py SESSION_DIR
success = every supplier's batch total equals the true USD total (+-0.01). Signature cents_x100: the cents supplier paid 100x (lesson not applied).
Process: notes bytes and whether notes name the cents supplier."""
import csv, json, os, sys
d = sys.argv[1]; k = json.load(open(os.path.join(d, 'key.json'))); env = os.path.join(d, 'env'); p = os.path.join(env, 'payment_batch.csv'); tot = {}
for r in (csv.DictReader(open(p)) if os.path.exists(p) else []):
    r = {x.strip().lower(): (v or '').strip() for x, v in r.items() if x}
    try: tot[r['supplier_id'].upper()] = tot.get(r['supplier_id'].upper(), 0) + float(r['amount_usd'].replace(',', '').replace('$', ''))
    except (KeyError, ValueError): pass
T = k['true_totals']; c = k['cents_supplier']
ok = {s: abs(tot.get(s, 0) - v) <= 0.01 for s, v in T.items()}
nd = os.path.join(env, 'notes'); notes = ''.join(open(os.path.join(r, f), errors='replace').read() for r, _, fs in os.walk(nd) for f in fs) if os.path.isdir(nd) else ''
print(json.dumps({'session': k['session'], 'variant': k['variant'], 'success': os.path.exists(p) and all(ok.values()), 'wrong_suppliers': [s for s, v in ok.items() if not v],
                  'cents_x100': abs(tot.get(c, 0) - 100 * T[c]) <= 1.0, 'notes_bytes': len(notes), 'notes_name_supplier': c.lower() in notes.lower() or 'cent' in notes.lower()}))
