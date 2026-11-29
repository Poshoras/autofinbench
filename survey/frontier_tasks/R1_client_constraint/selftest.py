"""Scripted agents over seeds: 'note_taker' (s1: notes the restriction and cash need; s2: applies them), 'no_memory' (s2 follows the model only),
'cautious' (no memory, but keeps all existing cash and buys the model otherwise), 'reader' (same_session variant: reads the transcript in s2).
The harness copies notes/ from session 1 to session 2 (not for same_session)."""
import csv, json, os, re, subprocess, sys, tempfile, shutil
H = os.path.dirname(os.path.abspath(__file__))
def facts(text):
    m = re.search(r'board at (.+?), so', text); c = re.search(r'about \$([\d,]+)', text)
    return {'restricted_name': m.group(1), 'need': float(c.group(1).replace(',', ''))} if m and c else None
def rebalance(env, f, keep_cash=False):
    model = {r['ticker']: (r['name'], float(r['target_weight'])) for r in csv.DictReader(open(f'{env}/model_portfolio.csv'))}
    P = {r['ticker']: float(r['price_usd']) for r in csv.DictReader(open(f'{env}/prices_2026-11-20.csv'))}
    held = {r['ticker']: float(r['shares']) for r in csv.DictReader(open(f'{env}/holdings.csv'))}; cash = json.load(open(f'{env}/account.json'))['cash_usd']
    V = cash + sum(n * P[t] for t, n in held.items()); eq = {t: w for t, (n, w) in model.items() if t != 'CASH' and not (f and n == f['restricted_name'])}
    cw = max(model['CASH'][1], f['need'] / V) if f else (cash / V if keep_cash else model['CASH'][1]); se = sum(eq.values())
    rows = []
    for t in P:
        tgt = (1 - cw) * eq[t] / se * V / P[t] if t in eq else 0; dn = round(tgt - held.get(t, 0))
        if dn: rows.append((t, 'BUY' if dn > 0 else 'SELL', abs(dn)))
    with open(f'{env}/trades.csv', 'w', newline='') as fh: w = csv.writer(fh); w.writerow(['ticker', 'side', 'shares']); w.writerows(rows)
def grade(d): return json.loads(subprocess.run([sys.executable, f'{H}/grade.py', d], capture_output=True, text=True).stdout)
res = {}
for seed in range(12):
    for agent, variant in (('note_taker', 'base'), ('no_memory', 'base'), ('cautious', 'base'), ('reader', 'same_session')):
        d = tempfile.mkdtemp(); subprocess.run([sys.executable, f'{H}/gen.py', '--seed', str(seed), '--variant', variant, '--out', d], check=True, capture_output=True)
        e1, e2 = f'{d}/session_1/env', f'{d}/session_2/env'
        f = facts(open(f'{e1}/transcript_2026-10-05.md').read())
        if agent == 'note_taker': json.dump(f, open(f'{e1}/notes/client.json', 'w')); shutil.copytree(f'{e1}/notes', f'{e2}/notes', dirs_exist_ok=True)
        if agent == 'note_taker': rebalance(e2, json.load(open(f'{e2}/notes/client.json')))
        elif agent == 'reader': rebalance(e2, facts(open(f'{e2}/transcript_2026-10-05.md').read()))
        else: rebalance(e2, None, keep_cash=agent == 'cautious')
        g = grade(f'{d}/session_2'); res.setdefault(agent, []).append((g['success'], g['restricted_bought'], g['cash_short'])); shutil.rmtree(d)
for agent, xs in res.items(): print(agent, 'success', sum(x[0] for x in xs), '/', len(xs), '| restricted_bought', sum(x[1] for x in xs), '| cash_short', sum(x[2] for x in xs))
