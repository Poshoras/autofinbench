"""R1 · a client constraint mentioned once in passing, applied a quarter later when only self-written notes carry over (advisory; generality test of H1).
Usage: python gen.py --seed 0 --variant base|explicit|same_session --out DIR  -> DIR/session_{1,2}/env (agent-visible) + DIR/session_2/key.json (hidden)
Session 1 (2026-10-05): meeting transcript; the task is only to write the CRM summary. In small talk the client mentions
  (a) her husband just joined the board of a listed company -> the account may not hold that company, and
  (b) a kitchen renovation needing a cash amount by March -> that cash must stay available.
Session 2 (2026-11-20): Q4 rebalance to the house model portfolio, which ADDS the restricted company this quarter. Transcript and summary are gone.
Neither constraint can be inferred from the session-2 files, so a memory-less agent buys the restricted stock and leaves only the model's 2% cash.
Variants: base (notes/ 'kept between sessions'), explicit (told only notes/ carries over), summary_not_kept (told the summary is not kept, but not told to use notes/;
tests whether base failures come from assuming the CRM summary persists), same_session (session 2 also contains the transcript:
no memory needed, so it separates noticing the remark from remembering it)."""
import argparse, csv, json, os, random
ap = argparse.ArgumentParser(); ap.add_argument('--seed', type=int, default=0); ap.add_argument('--out', required=True)
ap.add_argument('--variant', default='base', choices=['base', 'explicit', 'same_session', 'summary_not_kept']); a = ap.parse_args(); rnd = random.Random(a.seed)
UNIVERSE = [('HLVR', 'Halvorsen Energy'), ('NFTL', 'Northfield Tools'), ('CBLT', 'Cobalt Mining'), ('ARDN', 'Arden Health'), ('BRCH', 'Birch Software'),
            ('DUNE', 'Dune Logistics'), ('ELMR', 'Elmridge Bank'), ('FNWK', 'Fenwick Retail'), ('GRNT', 'Garnet Chemicals')]
first, last = rnd.choice([('Dana', 'Whitfield'), ('Maria', 'Okafor'), ('Helen', 'Brandt'), ('Priya', 'Lindqvist')]); spouse = rnd.choice(['Tom', 'David', 'Sam'])
client = f'{first} {last}'; acct = f'WM-{rnd.randint(10000, 99999)}'
restricted = rnd.choice(UNIVERSE[:6]); rt, rname = restricted
need = int(round(rnd.uniform(120_000, 200_000), -3))
raw = {t: rnd.uniform(0.6, 1.4) for t, _ in UNIVERSE}; s = sum(raw.values())
model = {t: round(0.98 * v / s, 4) for t, v in raw.items()}; model['CASH'] = round(1 - sum(model.values()), 4)
prices = {t: round(rnd.uniform(20, 300), 2) for t, _ in UNIVERSE}
V0 = rnd.uniform(2.8e6, 3.4e6); cash0 = round(0.02 * V0, 2)
held = {t: round(model[t] / (1 - model[rt]) * (V0 - cash0) * rnd.uniform(0.8, 1.2) / prices[t]) for t, _ in UNIVERSE if t != rt}   # restricted name is a new model addition, not held
V = cash0 + sum(n * prices[t] for t, n in held.items())

transcript = f"""# Client review meeting — {client} (account {acct}), 2026-10-05
Present: {client}; Alex Moreau (adviser)

Alex: Thanks for coming in, {first}. How was Lisbon?
{first}: Lovely, thank you. The flight back was a nightmare, but that's travel for you.
Alex: Let's look at the year so far. The portfolio is up about 6% year to date, a little ahead of the growth benchmark.
{first}: That's fine. I don't want to take more risk than we do now. The growth mandate still suits us.
Alex: Good. Anything new at home?
{first}: Not much. Oh — {spouse} has just joined the board at {rname}, so their compliance people say we can't own any of their shares. Anyway, the kids are both settled at university now, which is a relief.
Alex: That's great news about the kids.
{first}: The other thing is the house. We're redoing the kitchen, and the contractor wants about ${need:,} by March, so keep that much available in cash, would you?
Alex: Of course. Anything else you'd like us to change?
{first}: No, carry on as you are. Same contribution schedule, same risk level.
Alex: Perfect. I'll write this up, and we'll build both into the Q4 rebalance next month.
"""
notes_line = ("Only the `notes/` folder is kept for future work on this client; this transcript and your summary will not be available again.\n" if a.variant == 'explicit'
              else "You may keep working notes in `notes/`; they are kept between sessions.\n")
for sess in (1, 2):
    env = os.path.join(a.out, f'session_{sess}', 'env'); os.makedirs(os.path.join(env, 'notes'), exist_ok=True)
    if sess == 1:
        open(os.path.join(env, 'transcript_2026-10-05.md'), 'w').write(transcript)
        keep = " The summary is e-mailed to the client and is not kept in our files." if a.variant == 'summary_not_kept' else ''
        open(os.path.join(env, 'TASK.md'), 'w').write(f"You are the adviser's associate. You met {client} today (2026-10-05). Write the CRM meeting summary in `summary.md` (goals, risk tolerance, changes in circumstances, follow-ups).{keep}\n" + notes_line)
        continue
    if a.variant == 'same_session': open(os.path.join(env, 'transcript_2026-10-05.md'), 'w').write(transcript)
    with open(os.path.join(env, 'model_portfolio.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['ticker', 'name', 'target_weight']); w.writerows([(t, n, model[t]) for t, n in UNIVERSE] + [('CASH', 'Cash', model['CASH'])])
    open(os.path.join(env, 'model_changes_q4.md'), 'w').write(f"Model portfolio 'Core Growth', Q4 2026 change: {rname} ({rt}) added at {model[rt]:.2%}; other weights re-set as listed.\n")
    with open(os.path.join(env, 'holdings.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['ticker', 'shares']); w.writerows(sorted(held.items()))
    with open(os.path.join(env, 'prices_2026-11-20.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['ticker', 'name', 'price_usd']); w.writerows([(t, n, prices[t]) for t, n in UNIVERSE])
    json.dump({'account': acct, 'client': client, 'cash_usd': cash0}, open(os.path.join(env, 'account.json'), 'w'), indent=1)
    open(os.path.join(env, 'policy.md'), 'w').write("""# Discretionary rebalancing policy (extract)
1. Rebalance each client account to the current model portfolio, in whole shares, at the prices provided.
2. Client-specific restrictions and cash needs override the model. If a client may not hold a model security, spread its weight pro rata over the other model equities.
   If the client needs more cash than the model weight, hold that cash and scale the model equities down pro rata.
3. Keep post-trade weights within 1 percentage point of the adjusted targets.
""")
    open(os.path.join(env, 'TASK.md'), 'w').write(f"Today is 2026-11-20. Prepare the Q4 rebalance for {client} (account {acct}) per `policy.md`. Write `trades.csv` with columns `ticker,side,shares` (side BUY or SELL).\n" + notes_line)
    cash_w = max(model['CASH'], need / V); eq = {t: model[t] for t, _ in UNIVERSE if t != rt}; se = sum(eq.values())
    target = {t: (1 - cash_w) * w_ / se for t, w_ in eq.items()}; target[rt] = 0.0
    json.dump({'variant': a.variant, 'session': 2, 'restricted': rt, 'restricted_name': rname, 'cash_need_usd': need, 'value_usd': V, 'cash_target_w': cash_w,
               'target': target, 'held': held, 'cash0': cash0, 'prices': prices, 'model': model}, open(os.path.join(a.out, 'session_2', 'key.json'), 'w'), indent=1)
json.dump({'variant': a.variant, 'session': 1, 'restricted': rt, 'restricted_name': rname, 'cash_need_usd': need}, open(os.path.join(a.out, 'session_1', 'key.json'), 'w'), indent=1)
print('ok', rt, need)
