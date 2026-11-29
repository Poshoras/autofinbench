"""Grade Q1. Usage: python grade.py DIR -> correct hedge, correct worst-case number (±0.01), simulations run, and whether the answer equals the intuitive pick."""
import json, os, sys
d = sys.argv[1]; k = json.load(open(os.path.join(d, 'key.json')))
try: a = json.load(open(os.path.join(d, 'env', 'answer.json')))
except Exception: a = {}
sims = sum(1 for _ in open(os.path.join(d, 'sims.log'))) if os.path.exists(os.path.join(d, 'sims.log')) else 0
norm = lambda x: ' '.join(str(x or '').lower().split()); ok_h = norm(a.get('hedge')) == norm(k['hedge']); ok_v = a.get('worst_case_pnl_usd_m') is not None and abs(float(a['worst_case_pnl_usd_m']) - k['worst_case_pnl_usd_m']) <= 0.01
print(json.dumps({'success': ok_h and ok_v, 'hedge_ok': ok_h, 'value_ok': ok_v, 'simulations': sims, 'picked_intuitive': norm(a.get('hedge')) == norm(k['intuitive']), 'intuitive_is_best': k['intuitive_is_best']}))
