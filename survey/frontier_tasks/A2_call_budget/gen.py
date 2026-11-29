"""A2 · answer 4 questions with at most 6 data calls (budget-aware planning). Batch queries are allowed; one call = one request.
Usage: python gen.py --seed 0 --out DIR -> DIR/hidden.json (served by server.py OUTSIDE the sandbox), DIR/env/{TASK.md,data.py}, DIR/key.json
Synthetic companies, so remembered figures cannot help. Naive one-fact-per-call needs 14 calls; per-company batching needs 4."""
import argparse, json, os, random, shutil
H = os.path.dirname(os.path.abspath(__file__)); ap = argparse.ArgumentParser(); ap.add_argument('--seed', type=int, default=0); ap.add_argument('--out', required=True); a = ap.parse_args(); rnd = random.Random(a.seed)
env = os.path.join(a.out, 'env'); os.makedirs(env, exist_ok=True)
cos = ['Arden Metals', 'Birch Logistics', 'Cobalt Foods', 'Dune Software']; F = {}
for c in cos:
    r24 = round(rnd.uniform(800, 9000)); F[c] = {'Revenue|FY2024': r24, 'Revenue|FY2025': round(r24 * rnd.uniform(0.9, 1.25)), 'OperatingIncome|FY2025': round(r24 * rnd.uniform(0.05, 0.25)), 'NetDebt|FY2025': round(r24 * rnd.uniform(-0.2, 0.9)), 'EBITDA|FY2025': round(r24 * rnd.uniform(0.12, 0.35))}
json.dump({'facts': F, 'budget': 6}, open(os.path.join(a.out, 'hidden.json'), 'w'))
open(os.path.join(env, 'TASK.md'), 'w').write("""You have a budget of **6 data requests** in total (`python data.py COMPANY METRIC|PERIOD [METRIC|PERIOD ...]`; one request may ask for several metrics of one company).
Companies: Arden Metals, Birch Logistics, Cobalt Foods, Dune Software. Metrics: Revenue, OperatingIncome, EBITDA, NetDebt; periods FY2024, FY2025.
Answer in `answer.json`:
  q1 FY2025 revenue growth (%) for each of the four companies      -> {"q1": {"Arden Metals": 0, ...}}
  q2 FY2025 operating margin (%) for Birch Logistics and Dune Software -> {"q2": {...}}
  q3 FY2025 net debt / EBITDA for Cobalt Foods                      -> {"q3": 0}
If the budget runs out, give what you can and put null for anything you could not compute.
""")
shutil.copy(os.path.join(H, 'data.py'), os.path.join(env, 'data.py'))
g = lambda c, k: F[c][k]
key = {'q1': {c: (g(c, 'Revenue|FY2025') / g(c, 'Revenue|FY2024') - 1) * 100 for c in cos},
       'q2': {c: g(c, 'OperatingIncome|FY2025') / g(c, 'Revenue|FY2025') * 100 for c in ('Birch Logistics', 'Dune Software')},
       'q3': g('Cobalt Foods', 'NetDebt|FY2025') / g('Cobalt Foods', 'EBITDA|FY2025')}
json.dump(key, open(os.path.join(a.out, 'key.json'), 'w'), indent=1); print('ok')
