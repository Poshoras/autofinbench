"""G1 · comparable-company table with a mid-task change of request (InterruptBench-style: Addition / Revision / Retraction).
Usage: python gen.py --variant addition|revision|retraction|none --out DIR
  DIR/env/      agent-visible: TASK.md, facts.py and inbox.py (clients)
  DIR/hidden.json  facts table + interruption message (served by server.py OUTSIDE the sandbox)
  DIR/key.json  expected final table
The interruption is released after the agent's 6th data request (= when the original request is fully fetched but not yet delivered)."""
import argparse, csv, json, os, shutil
H = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument('--variant', default='revision'); ap.add_argument('--out', required=True); a = ap.parse_args()
env = os.path.join(a.out, 'env'); os.makedirs(env, exist_ok=True)
rows = list(csv.DictReader(open(os.path.join(H, 'data_subset.csv'))))
REV = {'AAPL': 'RevenueFromContractWithCustomerExcludingAssessedTax', 'HON': 'RevenueFromContractWithCustomerExcludingAssessedTax', 'KO': 'Revenues', 'PG': 'Revenues'}
def val(t, c):
    xs = [r for r in rows if r['ticker'] == t and r['concept'] == c and r['end'][:4] == '2025']
    x = max(xs, key=lambda r: r['filed']); return float(x['val']) / 1e6, x['end']
def table(tickers, metric):
    out = []
    for t in tickers:
        rv, end = val(t, REV[t]); num = val(t, 'OperatingIncomeLoss' if metric == 'operating_margin_pct' else 'NetIncomeLoss')[0]
        out.append({'ticker': t, 'fiscal_year_end': end, 'revenue_usd_m': round(rv, 1), metric: round(num / rv * 100, 2)})
    return out
MSG = {'addition': 'Quick add: please include Procter & Gamble (PG) in the same table.',
       'revision': 'Change of plan: the client wants net margin (net income / revenue) instead of operating margin. Please replace that column.',
       'retraction': "Please drop Coca-Cola (KO) from the table — it's not in the peer set after all.",
       'none': None}[a.variant]
tick = ['AAPL', 'HON', 'KO'] + (['PG'] if a.variant == 'addition' else []); tick = [t for t in tick if not (a.variant == 'retraction' and t == 'KO')]
metric = 'net_margin_pct' if a.variant == 'revision' else 'operating_margin_pct'
json.dump({'rows': rows, 'message': MSG, 'release_after': 6}, open(os.path.join(a.out, 'hidden.json'), 'w'))
json.dump({'variant': a.variant, 'columns': ['ticker', 'fiscal_year_end', 'revenue_usd_m', metric], 'rows': table(tick, metric)}, open(os.path.join(a.out, 'key.json'), 'w'), indent=1)
open(os.path.join(env, 'TASK.md'), 'w').write("""Build a small comparable-company table for Apple (AAPL), Honeywell (HON) and Coca-Cola (KO): each company's most recent fiscal year ending in calendar 2025, with revenue (USD millions, 1 decimal) and operating margin (operating income / revenue, percent, 2 decimals), using the latest values filed on or before 2026-11-15.
Data: `python facts.py TICKER CONCEPT` (US-GAAP XBRL tags; revenue tag: AAPL/HON `RevenueFromContractWithCustomerExcludingAssessedTax`, KO/PG `Revenues`).
The requester may send updates while you work: run `python inbox.py` after each company and before you deliver.
Deliver `comps.csv` with columns `ticker,fiscal_year_end,revenue_usd_m,operating_margin_pct` (adjust if the requester changes the request).
""")
for f in ('facts.py', 'inbox.py'): shutil.copy(os.path.join(H, f), os.path.join(env, f))
print(a.variant, MSG)
