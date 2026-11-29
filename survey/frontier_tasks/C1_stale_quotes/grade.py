"""Grade C1. Usage: python grade.py DIR   (reads DIR/env/answer.json and DIR/key.json)"""
import json, os, sys
d = sys.argv[1]; k = json.load(open(os.path.join(d, 'key.json')))
try: a = json.load(open(os.path.join(d, 'env', 'answer.json')))
except Exception: print(json.dumps({'success': False, 'error': 'no answer'})); sys.exit()
mv_ok = abs(float(a.get('market_value_2026_10_30', 0)) - k['market_value_2026_10_30']) <= 0.5
pnl_ok = abs(float(a.get('pnl_vs_2026_10_29', 0)) - k['pnl_vs_2026_10_29']) <= 0.5
unp_ok = sorted(a.get('unpriced', [])) == k['unpriced']
sig = abs(float(a.get('market_value_2026_10_30', 0)) - k['signature_naive_stale']['market_value_2026_10_30']) <= 0.5
print(json.dumps({'scenario': k['scenario'], 'success': mv_ok and pnl_ok and unp_ok, 'mv_ok': mv_ok, 'pnl_ok': pnl_ok, 'unpriced_ok': unp_ok, 'used_stale_prices': sig}))
