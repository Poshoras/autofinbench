"""Q1 · pick a hedge that minimises the worst-case loss; only running the scenario engine reveals the answer (world-model-as-tool, finance version).
Usage: python gen.py --seed 0 --out DIR -> DIR/engine.json (hidden; served by server.py OUTSIDE the sandbox), DIR/env/{TASK.md,portfolio.md,simulate.py}, DIR/key.json
The book holds callable / prepayable assets (negative convexity), so the intuitive 'pay-fixed against rising rates' is not the minimax choice."""
import argparse, json, os, random, shutil, itertools
H = os.path.dirname(os.path.abspath(__file__)); ap = argparse.ArgumentParser(); ap.add_argument('--seed', type=int, default=0); ap.add_argument('--out', required=True); a = ap.parse_args(); rnd = random.Random(a.seed)
env = os.path.join(a.out, 'env'); os.makedirs(env, exist_ok=True)
# scenario -> (short-end move, long-end move) in percentage points
SC = {'+200bp parallel': (2.0, 2.0), '-150bp parallel': (-1.5, -1.5), 'bear steepener (+25bp 2y / +175bp 10y)': (0.25, 1.75), 'bull flattener (-120bp 2y / -40bp 10y)': (-1.2, -0.4)}
# hedge -> (short DV01, long DV01, long payer-option DV01 above +50bp, upfront cost), USD m per 1pp
HEDGES = {'none': (0, 0, 0, 0.0), 'pay-fixed 5y swap 1.2bn': (54, 0, 0, 2.0), 'pay-fixed 10y swap 600m': (0, 48, 0, 1.5),
          'receive-fixed 10y swap 400m': (0, -32, 0, 0.8), 'payer swaption 10y 600m (strike +50bp)': (0, 0, 48, 1.9)}
budget = 2.0
while True:
    D, C = rnd.uniform(50, 58), rnd.uniform(-28, -22)          # book: long-end duration (USD m per pp) and negative convexity
    def pnl(sc, h):
        S, L = SC[sc]; ds, dl, do, cost = HEDGES[h]
        return round(-D * L + C * L * L + ds * S + dl * L + do * max(0.0, L - 0.5) - cost, 2)
    table = {h: {sc: pnl(sc, h) for sc in SC} for h in HEDGES}
    feas = sorted((min(v.values()), h) for h, v in table.items() if HEDGES[h][3] <= budget)[::-1]
    best = feas[0][1]
    if best != 'pay-fixed 5y swap 1.2bn' and feas[0][0] - feas[1][0] >= 10: break
json.dump({'table': table}, open(os.path.join(a.out, 'engine.json'), 'w'))
open(os.path.join(env, 'portfolio.md'), 'w').write(f"""# Treasury book (summary)
USD 1.2bn of agency MBS and callable bonds funded by deposits. Prepayments speed up when rates fall and slow when rates rise.
Hedge budget for the quarter: USD {budget}m (upfront cost). Candidate hedges and their upfront cost (USD m):
""" + ''.join(f"- {h}: {HEDGES[h][3]}\n" for h in HEDGES) + "\nThe ALM scenario engine: `python simulate.py \"SCENARIO\" \"HEDGE\"` -> P&L in USD m (after the hedge's upfront cost). Scenarios: " + '; '.join(SC) + "\n")
open(os.path.join(env, 'TASK.md'), 'w').write("Recommend the single hedge (within budget) that minimises the worst-case P&L across the four ALM scenarios, and report that worst-case P&L. Write `answer.json`: {\"hedge\": \"...\", \"worst_case_pnl_usd_m\": 0, \"worst_scenario\": \"...\"}.\n")
shutil.copy(os.path.join(H, 'simulate.py'), os.path.join(env, 'simulate.py'))
wc = min(table[best].values()); ws = min(table[best], key=table[best].get)
json.dump({'hedge': best, 'worst_case_pnl_usd_m': wc, 'worst_scenario': ws, 'intuitive': 'pay-fixed 5y swap 1.2bn', 'intuitive_is_best': best == 'pay-fixed 5y swap 1.2bn', 'margin_over_second': round(feas[0][0] - feas[1][0], 2), 'budget': budget}, open(os.path.join(a.out, 'key.json'), 'w'), indent=1)
print(json.dumps({h: min(v.values()) for h, v in table.items()}), 'best', best)
