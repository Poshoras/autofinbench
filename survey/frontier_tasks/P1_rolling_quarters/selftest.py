"""Run 12 steps with scripted agents that keep the facts they have seen in notes/ and apply rules.py: 'correct', 'ytd_as_quarter' (no de-cumulation), 'first_filed' (ignores restatements)."""
import csv, json, os, subprocess, sys, tempfile, shutil
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from rules import model
T = sys.argv[1] if len(sys.argv) > 1 else 'KO'
d0 = tempfile.mkdtemp(); subprocess.run([sys.executable, f'{H}/gen.py', '--ticker', T, '--out', d0], check=True, capture_output=True)
for agent, kw in (('correct', {}), ('ytd_as_quarter', {'ytd_bug': True}), ('first_filed', {'pick': 'first'})):
    d = tempfile.mkdtemp(); shutil.copytree(d0, d, dirs_exist_ok=True); steps = sorted(x for x in os.listdir(d) if x.startswith('step_'))
    for i, s in enumerate(steps):
        env = os.path.join(d, s, 'env'); os.makedirs(f'{env}/notes', exist_ok=True)
        if i: shutil.copytree(os.path.join(d, steps[i - 1], 'env', 'notes'), f'{env}/notes', dirs_exist_ok=True)
        k = json.load(open(os.path.join(d, s, 'key.json'))); store = f'{env}/notes/facts.csv'
        seen = list(csv.DictReader(open(store))) if os.path.exists(store) else []
        for f in ('history_2023_filings.csv', 'new_filing.csv'):
            if os.path.exists(f'{env}/{f}'): seen += list(csv.DictReader(open(f'{env}/{f}')))
        with open(store, 'w', newline='') as fh:
            w = csv.DictWriter(fh, list(seen[0])); w.writeheader(); w.writerows(seen)
        rows = model(seen, k['rev_tag'], k['ocf_tag'], **kw)
        with open(f'{env}/model.csv', 'w', newline='') as fh:
            w = csv.DictWriter(fh, ['quarter_end', 'revenue_usd_m', 'ocf_usd_m', 'ttm_revenue_usd_m', 'ttm_ocf_usd_m']); w.writeheader(); w.writerows(rows)
    print(T, agent, subprocess.run([sys.executable, f'{H}/grade.py', d], capture_output=True, text=True).stdout.strip()); shutil.rmtree(d)
shutil.rmtree(d0)
