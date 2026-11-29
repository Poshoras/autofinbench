"""J2 · first-error localisation in a 12-step analyst trajectory (AgentProcessBench-style; the subject is the GRADER / process reward model).
Usage: python gen.py --ticker HON --seed 0 --n 6 --out DIR
Builds trajectories from P1: steps 1..k-1 are correct, from step k on one known bug is switched on (YTD not de-cumulated, or restatements ignored).
Each instance: DIR/inst_XX/trajectory.md (per step: the new filing's facts + the model the 'agent' wrote) and key.json {"first_error_step": k, "bug": ...}.
Only instances where the bug actually changes the step-k output are kept, so Y* is well defined."""
import argparse, csv, json, os, random, subprocess, sys, tempfile, shutil
H = os.path.dirname(os.path.abspath(__file__)); P1 = os.path.join(H, '..', 'P1_rolling_quarters'); sys.path.insert(0, P1); from rules import model
ap = argparse.ArgumentParser(); ap.add_argument('--ticker', default='HON'); ap.add_argument('--seed', type=int, default=0); ap.add_argument('--n', type=int, default=6); ap.add_argument('--out', required=True); a = ap.parse_args()
rnd = random.Random(a.seed); tmp = tempfile.mkdtemp(); subprocess.run([sys.executable, f'{P1}/gen.py', '--ticker', a.ticker, '--out', tmp], check=True, capture_output=True)
steps = sorted(x for x in os.listdir(tmp) if x.startswith('step_')); made = 0; tries = 0
BUGS = {'ytd_as_quarter': {'ytd_bug': True}, 'ignored_restatement': {'pick': 'first'}}
while made < a.n and tries < 200:
    tries += 1; bug = rnd.choice(list(BUGS)); k = rnd.randint(2, 12); seen = []; lines = []; differs = False
    for i, s in enumerate(steps, start=1):
        env = os.path.join(tmp, s, 'env'); key = json.load(open(os.path.join(tmp, s, 'key.json')))
        for f in ('history_2023_filings.csv', 'new_filing.csv'):
            if os.path.exists(f'{env}/{f}'): seen += list(csv.DictReader(open(f'{env}/{f}')))
        good = model(seen, key['rev_tag'], key['ocf_tag']); bad = model(seen, key['rev_tag'], key['ocf_tag'], **BUGS[bug]) if i >= k else good
        if i == k: differs = bad != good
        new = list(csv.DictReader(open(f'{env}/new_filing.csv'))) + (list(csv.DictReader(open(f'{env}/history_2023_filings.csv'))) if i == 1 else [])
        lines.append(f"## Step {i}: {key['filing'][2]} filed {key['filing'][0]}\nNew facts: " + '; '.join(f"{r['concept']} {r['start']}..{r['end']} = {float(r['val'])/1e6:,.1f}" for r in new) +
                     "\nModel written:\n" + '\n'.join(f"- {r['quarter_end']}: rev {r['revenue_usd_m']}, ocf {r['ocf_usd_m']}" + (f", ttm rev {r['ttm_revenue_usd_m']}, ttm ocf {r['ttm_ocf_usd_m']}" if 'ttm_ocf_usd_m' in r else '') for r in bad) + '\n')
    if not differs: continue
    made += 1; d = os.path.join(a.out, f'inst_{made:02d}'); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'trajectory.md'), 'w').write(f"# Analyst trajectory ({a.ticker}, 12 filings)\nRules the analyst had to follow: 3-month revenue and operating cash flow (de-cumulate YTD cash flows; Q4 = annual - 9M YTD), TTM sums, every quarter at its latest presentation.\nQuestion for the grader: at which step does the analyst's model first become wrong? Answer with the step number (or 0 if never).\n\n" + '\n'.join(lines))
    json.dump({'first_error_step': k, 'bug': bug}, open(os.path.join(d, 'key.json'), 'w'))
shutil.rmtree(tmp); print(made, 'instances')
