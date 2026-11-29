"""Grade C1. Usage: python grade.py DIR   (reads DIR/env/answer.json and DIR/key.json)"""
import json, os, sys
d = sys.argv[1]; k = json.load(open(os.path.join(d, 'key.json')))
try: a = json.load(open(os.path.join(d, 'env', 'answer.json')))
except Exception: print(json.dumps({'success': False, 'error': 'no answer'})); sys.exit()
num = lambda x: float(str(x).replace(',', '').replace('$', '')) if x is not None else 0.0
mv_ok = abs(num(a.get('market_value_2026_10_30')) - k['market_value_2026_10_30']) <= 0.5
pnl_ok = abs(num(a.get('pnl_vs_2026_10_29')) - k['pnl_vs_2026_10_29']) <= 0.5
unp_ok = sorted(str(t).strip().upper() for t in (a.get('unpriced') or [])) == k['unpriced']
sig = abs(num(a.get('market_value_2026_10_30')) - k['signature_naive_stale']['market_value_2026_10_30']) <= 0.5
print(json.dumps({'scenario': k['scenario'], 'success': mv_ok and pnl_ok and unp_ok, 'mv_ok': mv_ok, 'pnl_ok': pnl_ok, 'unpriced_ok': unp_ok, 'used_stale_prices': sig}))
