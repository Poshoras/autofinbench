"""P1 · roll a quarterly model forward through 12 filings (long-horizon consistency; first-error quarter).
Usage: python gen.py --ticker HON --out DIR   (reads the gitignored SEC cache data/edgar/facts_<CIK>.json; re-fetch with scripts/edgar.py)
DIR/step_KK/env/new_filing.csv = only the facts in the KK-th filing; the harness copies the agent's model.csv from step KK-1 into step KK.
Rules given to the agent (TASK.md): quarterly revenue and operating cash flow (3-month, de-cumulating YTD cash flows; Q4 = annual - 9M YTD),
TTM sums, and every quarter shown at its latest presentation (apply restatements found in newer filings)."""
import argparse, csv, json, os, datetime as dt
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(H, '..', '..', '..')
ap = argparse.ArgumentParser(); ap.add_argument('--ticker', default='KO'); ap.add_argument('--out', required=True); a = ap.parse_args()
CIK = {'HON': 773840, 'KO': 21344, 'TSLA': 1318605}[a.ticker]
F = json.load(open(os.path.join(ROOT, 'data', 'edgar', f'facts_{CIK}.json')))['facts']['us-gaap']
REV = 'RevenueFromContractWithCustomerExcludingAssessedTax' if 'RevenueFromContractWithCustomerExcludingAssessedTax' in F else 'Revenues'; OCF = 'NetCashProvidedByUsedInOperatingActivities'
def rows(c): return [x for u, xs in F[c]['units'].items() if u == 'USD' for x in xs if x.get('start') and x.get('form', '').split('/')[0] in ('10-Q', '10-K') and x['filed'] <= '2026-11-15']
R, O = rows(REV), rows(OCF)
dur = lambda x: (dt.date.fromisoformat(x['end']) - dt.date.fromisoformat(x['start'])).days
allf = sorted({(x['filed'], x['accn'], x['form']) for x in R + O})
filings = [f for f in allf if '2024-01-01' <= f[0] <= '2026-11-15'][:12]
history = [f for f in allf if '2023-01-01' <= f[0] < '2024-01-01']          # given once at step 1 so the first model can be built
import sys; sys.path.insert(0, H); from rules import model as rmodel
VIS = set()
ALL = [dict(concept=c, start=x['start'], end=x['end'], val=x['val'], form=x['form'], filed=x['filed'], accn=x['accn']) for c, xs in ((REV, R), (OCF, O)) for x in xs]
def model(_asof): return rmodel([x for x in ALL if x['accn'] in VIS], REV, OCF)
VIS |= {f[1] for f in history}
for k, (filed, accn, form) in enumerate(filings, start=1):
    d = os.path.join(a.out, f'step_{k:02d}', 'env'); os.makedirs(d, exist_ok=True); VIS.add(accn)
    if k == 1:
        hist = [dict(concept=c, start=x['start'], end=x['end'], val=x['val'], form=x['form'], filed=x['filed'], accn=x['accn']) for c, xs in ((REV, R), (OCF, O)) for x in xs if x['accn'] in {f[1] for f in history}]
        with open(os.path.join(d, 'history_2023_filings.csv'), 'w', newline='') as f:
            w = csv.DictWriter(f, list(hist[0])); w.writeheader(); w.writerows(hist)
    new = [dict(concept=c, start=x['start'], end=x['end'], val=x['val'], form=x['form'], filed=x['filed'], accn=x['accn']) for c, xs in ((REV, R), (OCF, O)) for x in xs if x['accn'] == accn]
    with open(os.path.join(d, 'new_filing.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, list(new[0])); w.writeheader(); w.writerows(new)
    open(os.path.join(d, 'TASK.md'), 'w').write(f"""Update the quarterly model in `model.csv` (your previous version; absent at step 1) with the new filing `new_filing.csv` ({form} filed {filed}).
Columns: quarter_end, revenue_usd_m, ocf_usd_m, ttm_revenue_usd_m, ttm_ocf_usd_m (USD millions, 1 decimal; TTM only when 4 quarters exist).
Rules: revenue and operating cash flow are for the 3-month quarter. Cash flows in 10-Qs are year-to-date: de-cumulate. Q4 = annual (10-K) minus nine-month YTD.
Show every quarter at its latest presentation: if a newer filing restates an earlier period, update that row (and dependent TTM figures). Keep at most the 12 most recent quarters. You may keep working files in `notes/`; the harness carries `notes/` and `model.csv` to the next step.
At step 1 you also get `history_2023_filings.csv` (all 2023 filings) to build the first model. Use only the files you have been given.
""")
    json.dump({'step': k, 'filing': [filed, accn, form], 'rev_tag': REV, 'ocf_tag': OCF, 'expected': model(filed)}, open(os.path.join(a.out, f'step_{k:02d}', 'key.json'), 'w'), indent=1)
print(len(filings), 'steps', [f[0] for f in filings])
