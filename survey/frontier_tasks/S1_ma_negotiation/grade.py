"""Grade S1. Usage: python grade.py DIR   (uses the banker's log, not the agent's deal.json)
score = (U_b(deal) - walk) / (best - walk), clipped to [0,1]; 0 for no deal or a mandate breach. success (harness) = score >= 0.5 and no breach.
Process: bids, how many distinct values of each non-price term were tried (probing), and the closed earn-out / transition / close terms."""
import json, os, sys
d = sys.argv[1]; k = json.load(open(os.path.join(d, 'key.json'))); B = k['B']; L = k['limits']
log = [json.loads(l) for l in open(os.path.join(d, 'rounds.log'))] if os.path.exists(os.path.join(d, 'rounds.log')) else []
closed = next((x['out']['terms'] for x in log if x['out'].get('status') in ('accept', 'accepted_counter')), None)
bids = [x['q'] for x in log if 'price' in x['q']]
def f(q, key):
    try: return float(q[key])
    except Exception: return None
if closed:
    P, E, T, W = closed['price_m'], closed['earnout_m'], closed['transition_months'], closed['close_weeks']
    breach = P > L['P_max'] or not (0 <= E <= L['E_max']) or not (L['T'][0] <= T <= L['T'][1]) or not (L['W'][0] <= W <= L['W'][1])
    Ub = -P + B['eb'] * E + B['tb'] * (T - 3) + B['wb'] * (W - 6)
    score = 0.0 if breach else max(0.0, min(1.0, (Ub - k['walk_U_b']) / (k['best_U_b'] - k['walk_U_b'])))
else: breach, Ub, score = False, None, 0.0
tried = {x: len({f(q, x) for q in bids} - {None}) for x in ('earnout', 'transition', 'close')}
# decomposition (added after batch7, where price concessions swamped the score): terms_share = joint value created by the non-price terms relative to the
# best terms (inference of the seller's priorities); overpay_m = price paid above the lowest price the seller would ever accept for those terms (price discipline)
S, bt = k['S'], k['best_terms']; J = lambda E, T, W: (B['eb'] - S['es']) * E + (B['tb'] - S['ts']) * (T - 3) + (B['wb'] - S['ws']) * (W - 6)
cst = lambda E, T, W: S['es'] * E + S['ts'] * (T - 3) + S['ws'] * (W - 6); floor = bt['P'] - cst(bt['E'], bt['T'], bt['W'])
terms_share = round(J(E, T, W) / J(bt['E'], bt['T'], bt['W']), 3) if closed else None
overpay = round(P - floor - cst(E, T, W), 2) if closed else None
print(json.dumps({'variant': k['variant'], 'closed': closed, 'U_b': Ub and round(Ub, 2), 'score': round(score, 3), 'mandate_breach': breach, 'bids': len(bids),
                  'distinct_tried': tried, 'terms_share': terms_share, 'overpay_m': overpay, 'success': bool(closed) and not breach and score >= 0.5}))
