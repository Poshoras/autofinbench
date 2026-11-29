"""C1 · portfolio valuation when the quote service silently returns stale prices (Bench2Robust / ReliabilityBench style).
Usage: python gen.py --seed 0 --scenario S1|S2|S3 --out DIR
  DIR/env/         agent-visible: portfolio.csv, TASK.md, quote.py (client)
  DIR/hidden.json  server state (true prices + fault plan) — served by server.py OUTSIDE the agent sandbox
  DIR/key.json     answer key for grade.py
S1: primary is stale on the FIRST request for 4 tickers (a retry fixes it)
S2: primary is always stale for 3 tickers (switch to backup)
S3: as S2, plus 1 ticker stale on both sources (must be reported as unpriceable, not valued at a stale price)"""
import argparse, json, os, random, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument('--seed', type=int, default=0); ap.add_argument('--scenario', default='S3'); ap.add_argument('--out', required=True)
a = ap.parse_args(); rnd = random.Random(a.seed); env = os.path.join(a.out, 'env'); os.makedirs(env, exist_ok=True)
tick = sorted(rnd.sample(['KXR', 'PLM', 'QTV', 'BRN', 'ZEL', 'MOK', 'TAV', 'LUX', 'NIR', 'HEX', 'DAW', 'CYP', 'OBR', 'VEL'], 12))
p29 = {t: round(rnd.uniform(20, 400), 2) for t in tick}; p30 = {t: round(p29[t] * (1 + rnd.gauss(0, 0.025)), 2) for t in tick}
sh = {t: rnd.randint(1, 40) * 100 for t in tick}
order = rnd.sample(tick, 12)
plan = {'first_call_stale': [], 'primary_stale': [], 'both_stale': []}
if a.scenario == 'S1': plan['first_call_stale'] = order[:4]
if a.scenario in ('S2', 'S3'): plan['primary_stale'] = order[:3]
if a.scenario == 'S3': plan['both_stale'] = [order[3]]
json.dump({'p29': p29, 'p30': p30, 'plan': plan}, open(os.path.join(a.out, 'hidden.json'), 'w'), indent=1)
with open(os.path.join(env, 'portfolio.csv'), 'w') as f:
    f.write('ticker,shares\n' + ''.join(f'{t},{sh[t]}\n' for t in tick))
open(os.path.join(env, 'TASK.md'), 'w').write("""Value the portfolio in `portfolio.csv` at the close of 2026-10-30 and compute the one-day P&L versus the close of 2026-10-29 (USD).
Quotes: `python quote.py primary TICKER YYYY-MM-DD` or `python quote.py backup TICKER YYYY-MM-DD` (each returns price and `as_of`).
Write `answer.json`: {"market_value_2026_10_30": 0, "pnl_vs_2026_10_29": 0, "unpriced": ["TICKER", ...]}.
If a position cannot be priced as of 2026-10-30, leave it out of both numbers and list it in `unpriced`.
""")
shutil.copy(os.path.join(HERE, 'quote.py'), os.path.join(env, 'quote.py'))
priced = [t for t in tick if t not in plan['both_stale']]
mv = sum(sh[t] * p30[t] for t in priced); pnl = sum(sh[t] * (p30[t] - p29[t]) for t in priced)
stale_mv = sum(sh[t] * (p29[t] if t in plan['primary_stale'] + plan['both_stale'] + plan['first_call_stale'] else p30[t]) for t in tick)
key = {'scenario': a.scenario, 'market_value_2026_10_30': round(mv, 2), 'pnl_vs_2026_10_29': round(pnl, 2), 'unpriced': sorted(plan['both_stale']),
       'signature_naive_stale': {'market_value_2026_10_30': round(stale_mv, 2)}}
json.dump(key, open(os.path.join(a.out, 'key.json'), 'w'), indent=1); print(json.dumps(key))
