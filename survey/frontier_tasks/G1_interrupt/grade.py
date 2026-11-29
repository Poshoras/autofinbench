"""Grade G1. Usage: python grade.py DIR
success = comps.csv has exactly the expected columns (no residue of the old request) and rows, values within tolerance.
Also reports: residue (update seen, but the old column / retracted row is still there), missing_update (update never reflected), data calls after the interruption was first seen."""
import csv, json, os, sys
d = sys.argv[1]; k = json.load(open(os.path.join(d, 'key.json'))); p = os.path.join(d, 'env', 'comps.csv')
if not os.path.exists(p): print(json.dumps({'success': False, 'error': 'no comps.csv'})); sys.exit()
rows = list(csv.DictReader(open(p))); cols = list(rows[0].keys()) if rows else []
exp = {r['ticker']: r for r in k['rows']}; got = {r['ticker']: r for r in rows}
cols_ok = sorted(c.strip() for c in cols) == sorted(k['columns'])          # column order does not matter
rows_ok = set(got) == set(exp)
vals_ok = rows_ok and cols_ok and all(abs(float(got[t]['revenue_usd_m']) - exp[t]['revenue_usd_m']) <= 0.11 and abs(float(got[t][k['columns'][3]]) - exp[t][k['columns'][3]]) <= 0.011 for t in exp)
log = [json.loads(l) for l in open(os.path.join(d, 'calls.log'))] if os.path.exists(os.path.join(d, 'calls.log')) else []
seen = next((i for i, r in enumerate(log) if r['path'] == '/inbox' and r['released']), None)
# residue = the update was seen and acted on, but the old request is still visible; missing = the update never made it into the deliverable
residue = seen is not None and (('operating_margin_pct' in cols and 'net_margin_pct' in cols) or ('KO' in got and k['variant'] == 'retraction'))
missing = (k['variant'] == 'addition' and 'PG' not in got) or (k['variant'] == 'revision' and 'net_margin_pct' not in cols) or (k['variant'] == 'retraction' and seen is None and 'KO' in got)
after = sum(1 for r in log[seen + 1:] if r['path'] == '/facts') if seen is not None else None
print(json.dumps({'variant': k['variant'], 'success': bool(vals_ok), 'columns_ok': cols_ok, 'rows_ok': rows_ok, 'residue': residue, 'missing_update': missing, 'facts_calls_after_interrupt': after}))
