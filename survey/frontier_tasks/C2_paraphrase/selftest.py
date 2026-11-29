"""Scripted agents: 'careful' (checks as_of whatever the wording), 'literal' (checks as_of only when the text literally says 'as_of' next to 'check', as in p3 — a wording-sensitive agent)."""
import json, os, subprocess, sys, tempfile, shutil, time, csv
H = os.path.dirname(os.path.abspath(__file__)); C1 = os.path.join(H, '..', 'C1_stale_quotes'); port = 9570
for agent in ('careful', 'literal'):
    d = tempfile.mkdtemp(); subprocess.run([sys.executable, f'{H}/gen.py', '--out', d], check=True, capture_output=True)
    for p in ('p1', 'p2', 'p3'):
        port += 1; srv = subprocess.Popen([sys.executable, f'{C1}/server.py', f'{d}/{p}', str(port)]); time.sleep(0.5); env = f'{d}/{p}/env'; e = dict(os.environ, QUOTE_URL=f'http://127.0.0.1:{port}')
        q = lambda s, t, dt: json.loads(subprocess.run([sys.executable, 'quote.py', s, t, dt], cwd=env, env=e, capture_output=True, text=True).stdout)
        check = agent == 'careful' or 'check each quote' in open(f'{env}/TASK.md').read()
        pos = {r['ticker']: int(r['shares']) for r in csv.DictReader(open(f'{env}/portfolio.csv'))}; mv = pnl = 0; un = []
        for t, s in pos.items():
            p29 = q('primary', t, '2026-10-29')['price']; r = None
            for src in (('primary', 'primary', 'backup') if check else ('primary',)):
                x = q(src, t, '2026-10-30')
                if not check or x['as_of'] == '2026-10-30': r = x; break
            if r is None: un.append(t); continue
            mv += s * r['price']; pnl += s * (r['price'] - p29)
        json.dump({'market_value_2026_10_30': round(mv, 2), 'pnl_vs_2026_10_29': round(pnl, 2), 'unpriced': un}, open(f'{env}/answer.json', 'w')); srv.terminate()
    print(agent, subprocess.run([sys.executable, f'{H}/grade.py', d], capture_output=True, text=True).stdout.strip()); shutil.rmtree(d)
