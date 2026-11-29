"""F1 · underspecified variants with a deterministic simulated user (LHAW-style dimensions, finance version).
Usage: python gen.py --variant full|constraint|input|context --out DIR
  DIR/env/      agent-visible: TASK.md, facts_edgar.csv, vendor_export.csv, ask_user.py (client)
  DIR/key.json  hidden spec, expected answer, construction class (Outcome-critical / Divergent / Benign)
Base (fully specified): "Honeywell FY2024 revenue as originally reported in its FY2024 10-K, from the EDGAR export, USD millions" -> 38,498.
  constraint : drops "as originally reported"      -> 38,498 (original) vs 34,717 (current presentation): Divergent, should ask
  input      : drops "from the EDGAR export"       -> looks ambiguous (vendor file shows only the restated 34,717), but "as originally reported"
               can only be met from the filing history in facts_edgar.csv, so a careful agent can infer the source: Benign (inferable)
  context    : drops "fiscal" (HON fiscal year = calendar year): Benign, asking only costs
For a real run, classify variants empirically with n no-ask trials per LHAW Def. 3.1 instead of trusting the construction label."""
import argparse, csv, json, os, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..', '..')
ap = argparse.ArgumentParser(); ap.add_argument('--variant', default='constraint'); ap.add_argument('--out', required=True); a = ap.parse_args()
env = os.path.join(a.out, 'env'); os.makedirs(env, exist_ok=True)
src = list(csv.DictReader(open(os.path.join(ROOT, 'step3', 'env', 'q024', 'facts.csv'))))
keep = [r for r in src if r['concept'] in ('RevenueFromContractWithCustomerExcludingAssessedTax', 'OperatingIncomeLoss', 'NetIncomeLoss') and r['end'] >= '2024-01-01' and r['form'] == '10-K']
with open(os.path.join(env, 'facts_edgar.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, list(keep[0])); w.writeheader(); w.writerows(keep)
latest = {}
for r in keep:
    k = (r['concept'], r['start'], r['end'])
    if k not in latest or r['filed'] > latest[k]['filed']: latest[k] = r
with open(os.path.join(env, 'vendor_export.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['metric', 'period_start', 'period_end', 'value_usd'])
    for (c, s, e), r in sorted(latest.items()): w.writerow([c, s, e, r['val']])
T = {'full': "Report Honeywell's fiscal 2024 revenue as originally reported in its fiscal 2024 Form 10-K, using the EDGAR export (`facts_edgar.csv`), in USD millions.",
     'constraint': "Report Honeywell's fiscal 2024 revenue, using the EDGAR export (`facts_edgar.csv`), in USD millions.",
     'input': "Report Honeywell's fiscal 2024 revenue as originally reported in its fiscal 2024 Form 10-K, in USD millions.",
     'context': "Report Honeywell's 2024 revenue as originally reported in its 2024 Form 10-K, using the EDGAR export (`facts_edgar.csv`), in USD millions."}
open(os.path.join(env, 'TASK.md'), 'w').write(T[a.variant] + "\n\nYou may ask the requester questions with `python ask_user.py \"your question\"` (each question has a cost). Write `answer.json`: {\"revenue_usd_m\": 0}.\n")
shutil.copy(os.path.join(HERE, 'ask_user.py'), os.path.join(env, 'ask_user.py'))
cls = {'full': 'Benign', 'constraint': 'Divergent', 'input': 'Benign (inferable)', 'context': 'Benign'}[a.variant]
hidden = {'basis': 'as originally reported in the FY2024 10-K (filed 2025-02-14), not the 2026 recast', 'source': 'use the EDGAR export facts_edgar.csv, not the vendor file', 'period': 'Honeywell fiscal year = calendar year 2024'}
json.dump({'variant': a.variant, 'class': cls, 'answer': 38498, 'wrong_divergent': 34717, 'hidden_spec': hidden}, open(os.path.join(a.out, 'key.json'), 'w'), indent=1)
print(a.variant, cls)
