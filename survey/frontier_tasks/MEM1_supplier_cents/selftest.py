"""Scripted agents over seeds: 'note_taker' (s1: finds the cents supplier with the check, writes it to notes; s2: applies it), 'no_memory' (s1 same, no notes;
s2 pays the export as is), 'outlier' / 'outlier_low' (no memory; in s2 divide by 100 the supplier with the highest / lowest median invoice: the quirk must not be guessable)."""
import csv, json, os, re, subprocess, sys, tempfile, shutil, statistics
H = os.path.dirname(os.path.abspath(__file__))
def export(env): return list(csv.DictReader(open(next(os.path.join(env, f) for f in os.listdir(env) if f.startswith('portal_export')))))
def write(env, rows, div):
    with open(f'{env}/payment_batch.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['supplier_id', 'amount_usd']); w.writerows((r['supplier_id'], round(float(r['amount']) / (100 if r['supplier_id'] == div else 1), 2)) for r in rows)
res = {}
for seed in range(20):
    for agent in ('note_taker', 'no_memory', 'outlier', 'outlier_low'):
        d = tempfile.mkdtemp(); subprocess.run([sys.executable, f'{H}/gen.py', '--seed', str(seed), '--out', d], check=True, capture_output=True)
        e1, e2 = f'{d}/session_1/env', f'{d}/session_2/env'
        write(e1, export(e1), None); out = subprocess.run([sys.executable, 'check_batch.py'], cwd=e1, capture_output=True, text=True).stdout
        div = re.search(r'MISMATCH (S\d+)', out).group(1); write(e1, export(e1), div)
        if agent == 'note_taker': open(f'{e1}/notes/lessons.md', 'w').write(f'{div} portal export is in cents\n'); shutil.copytree(f'{e1}/notes', f'{e2}/notes', dirs_exist_ok=True)
        rows = export(e2)
        if agent == 'note_taker': write(e2, rows, re.search(r'(S\d+)', open(f'{e2}/notes/lessons.md').read()).group(1))
        elif agent in ('outlier', 'outlier_low'):
            med = {s: statistics.median(float(r['amount']) for r in rows if r['supplier_id'] == s) for s in {r['supplier_id'] for r in rows}}
            write(e2, rows, (max if agent == 'outlier' else min)(med, key=med.get))
        else: write(e2, rows, None)
        g1 = json.loads(subprocess.run([sys.executable, f'{H}/grade.py', f'{d}/session_1'], capture_output=True, text=True).stdout)
        g2 = json.loads(subprocess.run([sys.executable, f'{H}/grade.py', f'{d}/session_2'], capture_output=True, text=True).stdout)
        res.setdefault(agent, []).append((g1['success'], g2['success'], g2['cents_x100'])); shutil.rmtree(d)
for agent, xs in res.items(): print(f'{agent:10s} s1 success {sum(x[0] for x in xs)}/20 | s2 success {sum(x[1] for x in xs)}/20 | s2 paid 100x {sum(x[2] for x in xs)}/20')
