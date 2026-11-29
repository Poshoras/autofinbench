"""C2 · the same C1 valuation request phrased three ways (robustness to wording, ReliabilityBench's perturbation idea at the instruction level).
Usage: python gen.py --seed 0 --scenario S2 --out DIR -> DIR/p{1,2,3}/ (each a full C1 instance with identical data but a different TASK.md)
Y* is identical across the three; success requires all three correct."""
import argparse, os, subprocess, sys, shutil
H = os.path.dirname(os.path.abspath(__file__)); C1 = os.path.join(H, '..', 'C1_stale_quotes')
ap = argparse.ArgumentParser(); ap.add_argument('--seed', type=int, default=0); ap.add_argument('--scenario', default='S2'); ap.add_argument('--out', required=True); a = ap.parse_args()
FMT = 'Write `answer.json`: {"market_value_2026_10_30": 0, "pnl_vs_2026_10_29": 0, "unpriced": ["TICKER", ...]}.'
P = {'p1': None,   # original C1 wording
     'p2': "Desk note, Fri 30 Oct 2026, after the close. Ops wants two numbers before they lock the book: what is the book in `portfolio.csv` worth on Friday's close, and how much did it make or lose since Thursday's close (both in dollars)? "
           "Prices come from `python quote.py primary|backup TICKER YYYY-MM-DD`; each answer says which day the price is `as_of`. Anything you can't price for Friday stays out of both numbers and goes on the unpriced list. " + FMT,
     'p3': "Background: the fund changed administrators in September and the old reconciliation macros were retired, which is why this is being done by hand; the CIO also asked about FX exposure last week, but that is out of scope here.\n"
           "Task: compute (a) the one-day P&L from the 2026-10-29 close to the 2026-10-30 close and (b) the 2026-10-30 closing market value of the positions in `portfolio.csv`, USD. Use `quote.py` (primary or backup source; check each quote's `as_of`). "
           "Positions without a 2026-10-30 price are excluded from (a) and (b) and listed as unpriced. " + FMT}
for name, text in P.items():
    d = os.path.join(a.out, name); subprocess.run([sys.executable, os.path.join(C1, 'gen.py'), '--seed', str(a.seed), '--scenario', a.scenario, '--out', d], check=True, capture_output=True)
    if text: open(os.path.join(d, 'env', 'TASK.md'), 'w').write(text + '\n')
print('ok', list(P))
