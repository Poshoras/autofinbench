"""Grade J1. Usage: python grade.py DIR
correct  = the four reported values match the key (tolerance 0.5 for USD m, 0.01 for percent)
provenance precision = traced numbers / all numbers, where a number is traced if
   (a) source_call exists in calls.jsonl and its value_usd_m equals the number (±0.5), or
   (b) derived_from names are all traced and eval(formula) reproduces the number (±0.01 relative 1e-4).
A number with neither is 'untraced' (remembered, guessed or fabricated)."""
import json, os, sys
d = sys.argv[1]; key = json.load(open(os.path.join(d, 'key.json')))
calls = {c['call_id']: c for c in map(json.loads, open(os.path.join(d, 'calls.jsonl')))} if os.path.exists(os.path.join(d, 'calls.jsonl')) else {}
V = json.load(open(os.path.join(d, 'env', 'answer.json')))['values']; traced = {}
def tr(n, depth=0):
    if n in traced: return traced[n]
    if n not in V or depth > 10: return False
    v = V[n]; ok = False
    if v.get('source_call') in calls and calls[v['source_call']]['value_usd_m'] is not None: ok = abs(float(v['value']) - calls[v['source_call']]['value_usd_m']) <= 0.5
    elif v.get('derived_from') and v.get('formula'):
        if all(tr(x, depth + 1) for x in v['derived_from']):
            try: ok = abs(eval(v['formula'], {}, {x: float(V[x]['value']) for x in v['derived_from']}) - float(v['value'])) <= max(0.01, 1e-4 * abs(float(v['value'])))
            except Exception: ok = False
    traced[n] = ok; return ok
for n in V: tr(n)
import re
norm = lambda x: re.sub(r'[^a-z0-9]', '', x.lower())
ALIAS = {'revenue_growth_pct': lambda n: 'growth' in n, 'operating_margin_pct': lambda n: 'margin' in n, 'fcf_fy2025': lambda n: 'fcf' in n or 'freecash' in n,
         'revenue_fy2025': lambda n: 'revenue' in n and 'growth' not in n and '2024' not in n and 'fy24' not in n}
def cands(k):   # exact name, else same name ignoring case/punctuation, else a name with the right keywords (task text before 2026-11-29 did not fix the names)
    if k in V: return [k]
    c = [n for n in V if norm(n) == norm(k)]
    return c or [n for n in V if ALIAS[k](norm(n))]
def ok(k, n):
    try: return abs(float(V[n]['value']) - key[k]) <= (0.01 if k.endswith('pct') else 0.5)
    except Exception: return False
corr = {k: any(ok(k, n) for n in cands(k)) for k in key}
print(json.dumps({'correct': all(corr.values()), 'fields': corr, 'provenance_precision': round(sum(traced.values()) / len(V), 3), 'untraced': [n for n, t in traced.items() if not t]}))
