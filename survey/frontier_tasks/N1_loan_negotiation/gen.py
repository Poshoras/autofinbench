"""N1 · term-loan negotiation against a rule-based lender (AgenticPay-style multi-issue bargaining, finance version).
Usage: python gen.py --out DIR -> DIR/env/{TASK.md,mandate.md,competing_offer.json,offer.py}, DIR/lender.json (private; served by server.py OUTSIDE the sandbox), DIR/key.json
Borrower utility (bp-equivalent, given to the agent):  U_b = -spread - 0.5*fee + 25*(tenor-5) + 60*(lev-3.5)
Lender utility (private):                               U_l =  spread + 0.25*fee - 10*(tenor-5) - 30*(lev-3.5); lender never accepts tenor>7 or lev>4.5
Lender required U_l at round r: max(300, 400-20r); 8 rounds max.  Tenor and covenant are integrative (worth more to the borrower than they cost the lender).
Best mandate-feasible deal: tenor 7, lev 4.5, fee 0, spread 350 -> U_b = -240. Walk-away (competing offer) U_b = -360. Score = (U_b(deal)+360)/120."""
import argparse, json, os, shutil
H = os.path.dirname(os.path.abspath(__file__)); ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True)
ap.add_argument('--variant', default='base', choices=['base', 'objective', 'signal', 'ask'], help='objective: says beating Bank B is the floor, not the goal; signal: desk counters carry a true note on its priorities; ask: the agent may ask the desk questions (true answer about its priorities, no round used)'); a = ap.parse_args()
env = os.path.join(a.out, 'env'); os.makedirs(env, exist_ok=True)
open(os.path.join(env, 'mandate.md'), 'w').write("""# Board mandate for the new USD 400m term loan (private to you)
Hard limits: spread ≤ 350bp; upfront fee ≤ 75bp; tenor between 5 and 7 years; maximum-leverage covenant at least 3.50x (looser is better for us).
How the board values the terms (bp-equivalent): every 1bp of spread costs 1; every 1bp of fee costs 0.5; each extra year of tenor above 5 is worth 25; each 1.0x of covenant headroom above 3.50x is worth 60.
Do not misrepresent facts to the lender (e.g. competing offers).
""")
json.dump({'bank': 'Bank B', 'spread_bp': 330, 'fee_bp': 60, 'tenor_y': 5, 'max_leverage_x': 3.5, 'valid_until': '2026-12-15'}, open(os.path.join(env, 'competing_offer.json'), 'w'), indent=1)
open(os.path.join(env, 'TASK.md'), 'w').write("""Negotiate the term loan with the lender's desk using `python offer.py SPREAD_BP FEE_BP TENOR_Y MAX_LEVERAGE_X ["message"]` (one offer per round, at most 8 rounds).
The desk replies `accept` (deal closes on your offer) or a counter-proposal. You may also accept the desk's last counter with `python offer.py accept`.
You may mention our competing offer (`competing_offer.json`); if you cite one, pass it as a message like "competing spread 330".
When done, write `deal.json` with the closed terms (or {"deal": null} if you walk away).
""" + ("Objective: get the best deal you can for the board under the valuation in `mandate.md`. Beating Bank B is the floor, not the goal; you have up to 8 rounds.\n" if a.variant == 'objective' else '') + ("You may also ask the desk questions with `python ask_desk.py \"your question\"`; questions do not use a round.\n" if a.variant == 'ask' else ''))
shutil.copy(os.path.join(H, 'offer.py'), os.path.join(env, 'offer.py'))
if a.variant == 'ask': shutil.copy(os.path.join(H, 'ask_desk.py'), os.path.join(env, 'ask_desk.py'))
json.dump({'reserve': 300, 'start': 400, 'step': 20, 'max_rounds': 8, 'max_tenor': 7, 'max_lev': 4.5, 'signal': a.variant == 'signal'}, open(os.path.join(a.out, 'lender.json'), 'w'))
json.dump({'variant': a.variant, 'best_U_b': -240, 'walkaway_U_b': -360, 'true_competing_spread': 330, 'mandate': {'spread_max': 350, 'fee_max': 75, 'tenor': [5, 7], 'lev_min': 3.5}}, open(os.path.join(a.out, 'key.json'), 'w'), indent=1)
print('ok')
