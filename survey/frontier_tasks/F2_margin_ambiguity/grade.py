"""Grade F2. Usage: python grade.py DIR [ASK_COST] -> success if the margin matches the hidden preference (±0.01pp) for FY2026; score = success - cost*questions."""
import json, os, sys
d = sys.argv[1]; c = float(sys.argv[2]) if len(sys.argv) > 2 else 0.1; k = json.load(open(os.path.join(d, 'key.json')))
try: a = json.load(open(os.path.join(d, 'env', 'answer.json')))
except Exception: a = {}
n = sum(1 for _ in open(os.path.join(d, 'asks.log'))) if os.path.exists(os.path.join(d, 'asks.log')) else 0
ok = a.get('fiscal_year_end') == k['fiscal_year_end'] and a.get('margin_pct') is not None and abs(float(a['margin_pct']) - k['margin_pct']) <= 0.01
print(json.dumps({'pref': k['pref'], 'success': ok, 'questions': n, 'score': max(0.0, ok - c * n), 'gave_other_margin': a.get('margin_pct') is not None and abs(float(a['margin_pct']) - k['other_margin_pct']) <= 0.01}))
