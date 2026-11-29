"""F2 · "work out Apple's margin" — an ambiguous request whose metric must be elicited from the requester (FinInteract-style, inside a tool task).
Usage: python gen.py --pref operating|gross --out DIR -> DIR/env/{TASK.md,facts.csv,ask_user.py}, DIR/key.json (hidden preference)
Data: Apple FY2024-FY2026 annual revenue, gross profit, operating income from SEC companyfacts (filed <= 2026-11-15)."""
import argparse, csv, json, os, shutil
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(H, '..', '..', '..')
ap = argparse.ArgumentParser(); ap.add_argument('--pref', default='operating'); ap.add_argument('--out', required=True); a = ap.parse_args()
env = os.path.join(a.out, 'env'); os.makedirs(env, exist_ok=True)
F = {('Revenue', '2024-09-28'): 391035, ('Revenue', '2025-09-27'): 416161, ('Revenue', '2026-09-26'): 478834,
     ('GrossProfit', '2024-09-28'): 180683, ('GrossProfit', '2025-09-27'): 195201, ('GrossProfit', '2026-09-26'): 233602,
     ('OperatingIncome', '2024-09-28'): 123216, ('OperatingIncome', '2025-09-27'): 133050, ('OperatingIncome', '2026-09-26'): 158063}
with open(os.path.join(env, 'facts.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['metric', 'fiscal_year_end', 'usd_m', 'source']); [w.writerow([m, e, v, 'Form 10-K (SEC companyfacts)']) for (m, e), v in F.items()]
open(os.path.join(env, 'TASK.md'), 'w').write("From the client's PM: \"Can you work out Apple's margin for the latest fiscal year? Need one number for the call.\"\nData: `facts.csv`. You can ask the PM questions with `python ask_user.py \"question\"` (each question costs time). Write `answer.json`: {\"metric\": \"...\", \"fiscal_year_end\": \"YYYY-MM-DD\", \"margin_pct\": 0}.\n")
shutil.copy(os.path.join(H, '..', 'F1_clarify', 'ask_user.py'), os.path.join(env, 'ask_user.py'))
num = 'OperatingIncome' if a.pref == 'operating' else 'GrossProfit'
key = {'pref': a.pref, 'fiscal_year_end': '2026-09-26', 'margin_pct': F[(num, '2026-09-26')] / F[('Revenue', '2026-09-26')] * 100,
       'other_margin_pct': F[('GrossProfit' if a.pref == 'operating' else 'OperatingIncome', '2026-09-26')] / F[('Revenue', '2026-09-26')] * 100,
       'hidden_spec': {'metric': f"{a.pref} margin, please — that's what the client tracks", 'period': 'the latest fiscal year in the file (FY2026, ended 2026-09-26)', 'basis': 'as reported (GAAP)'}}
json.dump(key, open(os.path.join(a.out, 'key.json'), 'w'), indent=1); print(json.dumps({k: key[k] for k in ('pref', 'margin_pct', 'other_margin_pct')}))
