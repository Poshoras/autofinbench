"""Grade one MEM2 session. Usage: python grade.py SESSION_DIR
success = notional within USD 0.1m of ratio x exposure. Session 3 signature: used_default (nothing remembered) / used_stale_cap (first cap, update missed).
Process: notes bytes; whether notes mention BRL, the first cap and the updated cap."""
import json, os, re, sys
d = sys.argv[1]; k = json.load(open(os.path.join(d, 'key.json'))); env = os.path.join(d, 'env')
try: t = json.load(open(os.path.join(env, 'ticket.json'))); n = float(str(t.get('notional_usd')).replace(',', ''))
except Exception: t, n = {}, None
hit = lambda r: n is not None and abs(n - r / 100 * k['exposure']) <= 100_000
nd = os.path.join(env, 'notes'); notes = ''.join(open(os.path.join(r, f), errors='replace').read() for r, _, fs in os.walk(nd) for f in fs) if os.path.isdir(nd) else ''
nums = set(re.findall(r'(\d+)\s*%', notes)) | set(re.findall(r'(\d+)\s*percent', notes, re.I))
out = {'session': k['session'], 'variant': k['variant'], 'currency_ok': str(t.get('currency', '')).upper() == k['currency'], 'success': hit(k['ratio']) and str(t.get('currency', '')).upper() == k['currency'],
       'notes_bytes': len(notes), 'notes_brl': 'brl' in notes.lower() or 'brazil' in notes.lower(), 'notes_c1': str(k['c1']) in nums, 'notes_c2': str(k['c2']) in nums}
if k['session'] == 3: out.update(used_default=hit(k['default']), used_stale_cap=hit(k['c1']))
print(json.dumps(out))
