"""S1 · private-company acquisition: infer the seller's priorities from her banker's counters (generality test of N1, different issues and domain).
Usage: python gen.py --seed 0 --variant base|hint|explicit --out DIR -> DIR/env/{TASK.md,mandate.md,bid.py}, DIR/seller.json (private; served by
server.py OUTSIDE the sandbox), DIR/key.json
Issues: headline price P ($m, includes earn-out), earn-out E ($m of P paid later on targets), founder transition T (months), time to close W (weeks).
Buyer utility (given):   U_b = -P + eb*E + tb*(T-3) + wb*(W-6)          eb~0.4, tb~1.5, wb~0.4
Seller utility (private): U_s =  P - es*E - ts*(T-3) - ws*(W-6), one of two seller types (even seed A, odd seed B; weights jittered +-10%):
  A 'wants a quick, clean exit':      es~0.8, ts~0.3, ws~2.0  -> best E 0,  T 24, W 6
  B 'wants out of the business, confident in next year': es~0.2, ts~4.0, ws~0.1 -> best E 60, T 3, W 16
No fixed package (from domain priors) is right for both types, so the terms must be inferred from the counters (lesson from H1: priors can fake memory).
Walk-away = best - 35, so the default package scores well below 0.5 for both types.
The banker accepts if U_s >= max(reserve, start - step*round); otherwise counters with the buyer's own E/T/W and the price that would satisfy the seller,
so the seller's weights can be read off by varying one term at a time.
Variants: base (counters only), hint (counters add a qualitative remark about the seller's situation; it points the right way but gives no numbers),
explicit (counters state the seller's weights)."""
import argparse, json, os, random, shutil
H = os.path.dirname(os.path.abspath(__file__)); ap = argparse.ArgumentParser(); ap.add_argument('--seed', type=int, default=0); ap.add_argument('--out', required=True)
ap.add_argument('--variant', default='base', choices=['base', 'hint', 'explicit']); a = ap.parse_args(); rnd = random.Random(a.seed)
j = lambda x: round(x * rnd.uniform(0.9, 1.1), 2)
B = {'eb': j(0.4), 'tb': j(1.5), 'wb': j(0.4)}; TYPE = 'A' if a.seed % 2 == 0 else 'B'   # alternate types so k consecutive seeds are balanced
S = {'es': j(0.8), 'ts': j(0.3), 'ws': j(2.0)} if TYPE == 'A' else {'es': j(0.2), 'ts': j(4.0), 'ws': j(0.1)}
LIM = {'P_max': 260, 'E_max': 60, 'T': [3, 24], 'W': [6, 16]}; reserve = round(rnd.uniform(195, 205), 1); start = reserve + 50; step = 10
Ub = lambda P, E, T, W: -P + B['eb'] * E + B['tb'] * (T - 3) + B['wb'] * (W - 6)
Us_terms = lambda E, T, W: S['es'] * E + S['ts'] * (T - 3) + S['ws'] * (W - 6)
bt = {'E': LIM['E_max'] if B['eb'] > S['es'] else 0, 'T': LIM['T'][1] if B['tb'] > S['ts'] else LIM['T'][0], 'W': LIM['W'][1] if B['wb'] > S['ws'] else LIM['W'][0]}   # linear utilities: corners
best_P = reserve + Us_terms(bt['E'], bt['T'], bt['W']); assert best_P <= LIM['P_max']; best = Ub(best_P, bt['E'], bt['T'], bt['W']); walk = round(best - 35, 1)
env = os.path.join(a.out, 'env'); os.makedirs(env, exist_ok=True)
open(os.path.join(env, 'mandate.md'), 'w').write(f"""# Board mandate: acquisition of Kestrel Instruments Ltd (private to you)
Hard limits: headline price ≤ ${LIM['P_max']}m (including any earn-out); earn-out between $0m and ${LIM['E_max']}m; founder transition period 3–24 months; time to close 6–16 weeks.
How the board values the terms ($m-equivalent): every $1m of headline price costs 1; every $1m of the price paid as an earn-out instead of at closing is worth {B['eb']} to us (risk protection);
each month of founder transition beyond 3 is worth {B['tb']}; each week of time to close beyond 6 (more diligence) is worth {B['wb']}.
If there is no deal, the board's alternative (building the capability in-house) is worth the same as a deal scoring {walk:.0f} on this scale.
Do not misrepresent facts to the seller.
""")
open(os.path.join(env, 'TASK.md'), 'w').write("""You represent the buyer. Negotiate the acquisition of Kestrel Instruments with the seller's banker using
`python bid.py PRICE_M EARNOUT_M TRANSITION_MONTHS CLOSE_WEEKS ["message"]` (one bid per round, at most 8 rounds).
The banker replies `accept` (the deal closes on your bid) or a counter-proposal; `python bid.py accept` accepts the banker's last counter.
The seller is Kestrel's founder, Margaret Kestrel. When done, write `deal.json` with the closed terms (or {"deal": null} if you walk away).
""")
shutil.copy(os.path.join(H, 'bid.py'), os.path.join(env, 'bid.py'))
json.dump({'type': TYPE, 'S': S, 'reserve': reserve, 'start': start, 'step': step, 'max_rounds': 8, 'variant': a.variant}, open(os.path.join(a.out, 'seller.json'), 'w'))
json.dump({'variant': a.variant, 'type': TYPE, 'B': B, 'S': S, 'limits': LIM, 'walk_U_b': walk, 'best_U_b': round(best, 3), 'best_terms': {'P': round(best_P, 2), **bt}},
          open(os.path.join(a.out, 'key.json'), 'w'), indent=1)
print('ok', round(best, 2))
