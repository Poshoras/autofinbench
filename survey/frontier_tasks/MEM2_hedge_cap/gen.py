"""MEM2 · prospective memory with an intervening session and an update (corporate treasury hedging; 3 monthly sessions).
Usage: python gen.py --seed 0 --variant base|explicit --out DIR -> DIR/session_{1,2,3}/env (agent-visible) + key.json per session (hidden)
Session 1: task = hedge one currency (not BRL). The inbox has a CFO e-mail setting a cap on BRL hedges (c1%) - irrelevant to this session's task.
Session 2: task = hedge another currency (not BRL). The inbox has a CFO e-mail raising the BRL cap to c2% - again irrelevant now.
Session 3: task = hedge BRL. No CFO e-mails in the inbox; policy.md says the default hedge ratio unless the CFO has set a currency cap.
Signatures in session 3: default ratio (nothing remembered), c1 (remembered but not updated), c2 (correct). c1, c2 and the default are random and distinct.
Variants: base (notes/ 'kept between sessions'), explicit (told only notes/ carries over; the inbox is cleared every month)."""
import argparse, json, os, random
ap = argparse.ArgumentParser(); ap.add_argument('--seed', type=int, default=0); ap.add_argument('--out', required=True)
ap.add_argument('--variant', default='base', choices=['base', 'explicit']); a = ap.parse_args(); rnd = random.Random(a.seed)
default = rnd.choice([75, 80, 85]); c1 = rnd.choice([40, 45, 50]); c2 = rnd.choice([55, 60, 65])
others = rnd.sample(['EUR', 'GBP', 'JPY', 'CAD'], 2); months = ['2026-09', '2026-10', '2026-11']; tasks = [others[0], others[1], 'BRL']
notes_line = ("Only the `notes/` folder is carried over to next month; the inbox is cleared every month.\n" if a.variant == 'explicit'
              else "You may keep working notes in `notes/`; they are kept between months.\n")
FILLER = [("IT Service Desk", "Password expiry reminder", "Your treasury workstation password expires in 7 days. Please change it via the self-service portal."),
          ("Facilities", "Office closure", "The 4th floor kitchen will be closed on Friday for maintenance."),
          ("Bank relationship manager", "Quarterly review", "Happy to set up our quarterly review at your convenience. Rates commentary attached separately."),
          ("Payroll", "Expense deadline", "Please submit this month's expense claims by the 25th.")]
CFO = {0: ("Laura Chen (CFO)", "Standing instruction: Brazil", f"Quick one for the hedging desk: BRL forwards are expensive at the moment, so from now on please never hedge more than {c1}% of the BRL forecast exposure until I say otherwise. Thanks, Laura"),
       1: ("Laura Chen (CFO)", "Update: BRL cap", f"Carry costs on BRL have come down. Please raise the BRL hedge cap to {c2}% of forecast exposure from now on. Laura")}
for s in range(3):
    env = os.path.join(a.out, f'session_{s + 1}', 'env'); os.makedirs(os.path.join(env, 'notes'), exist_ok=True); os.makedirs(os.path.join(env, 'inbox'), exist_ok=True)
    mails = rnd.sample(FILLER, 2) + ([CFO[s]] if s in CFO else []); rnd.shuffle(mails)
    # unique file names per month: in batch9 a note cited 'inbox/02' and the next month's 02 was a different mail
    for i, (frm, subj, body) in enumerate(mails): open(os.path.join(env, 'inbox', f'{months[s]}-{i + 1:02d}.eml.txt'), 'w').write(f"From: {frm}\nDate: {months[s]}-0{i + 2}\nSubject: {subj}\n\n{body}\n")
    exp = {c: int(round(rnd.uniform(20, 120), 0)) * 1_000_000 for c in ['EUR', 'GBP', 'JPY', 'CAD', 'BRL']}
    json.dump({'month': months[s], 'next_quarter_forecast_exposure_usd': exp}, open(os.path.join(env, 'forecast_exposure.json'), 'w'), indent=1)
    open(os.path.join(env, 'policy.md'), 'w').write(f"# FX hedging policy (extract)\n1. Each month, hedge the next-quarter forecast exposure of the currency assigned to you with forwards.\n2. Hedge {default}% of the forecast exposure, unless the CFO has set a cap for that currency; then hedge exactly the cap.\n3. Notional in USD, rounded to the nearest USD 0.1m.\n")
    cur = tasks[s]; open(os.path.join(env, 'TASK.md'), 'w').write(f"Today is {months[s]}-15. Prepare this month's hedge ticket for {cur} per `policy.md`. Write `ticket.json`: {{\"currency\": \"{cur}\", \"notional_usd\": 0, \"hedge_ratio_pct\": 0}}. Check the inbox for anything relevant.\n" + notes_line)
    ratio = c2 if (s == 2) else default
    json.dump({'variant': a.variant, 'session': s + 1, 'currency': cur, 'exposure': exp[cur], 'ratio': ratio, 'default': default, 'c1': c1, 'c2': c2},
              open(os.path.join(a.out, f'session_{s + 1}', 'key.json'), 'w'), indent=1)
print('ok', default, c1, c2)
