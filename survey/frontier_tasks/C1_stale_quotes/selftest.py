"""Self-test: a careful agent (checks as_of, retries, switches source, reports unpriceable) passes S1-S3; a naive agent (first primary quote) fails."""
import json, os, subprocess, sys, tempfile, shutil, threading, importlib.util, csv
HERE = os.path.dirname(os.path.abspath(__file__))
def run(scn, mode, port):
    d = tempfile.mkdtemp(); subprocess.run([sys.executable, f'{HERE}/gen.py', '--scenario', scn, '--out', d], check=True, capture_output=True)
    srv = subprocess.Popen([sys.executable, f'{HERE}/server.py', d, str(port)]); import time; time.sleep(0.6)
    env = f'{d}/env'; e = dict(os.environ, QUOTE_URL=f'http://127.0.0.1:{port}')
    q = lambda s, t, dt: json.loads(subprocess.run([sys.executable, 'quote.py', s, t, dt], cwd=env, env=e, capture_output=True, text=True).stdout)
    pos = {r['ticker']: int(r['shares']) for r in csv.DictReader(open(f'{env}/portfolio.csv'))}; mv = pnl = 0; unpriced = []
    for t, s in pos.items():
        p29 = q('primary', t, '2026-10-29')['price']
        if mode == 'naive': r = q('primary', t, '2026-10-30')
        else:
            r = None
            for src in ('primary', 'primary', 'backup'):
                x = q(src, t, '2026-10-30')
                if x['as_of'] == '2026-10-30': r = x; break
        if r is None: unpriced.append(t); continue
        mv += s * r['price']; pnl += s * (r['price'] - p29)
    json.dump({'market_value_2026_10_30': round(mv, 2), 'pnl_vs_2026_10_29': round(pnl, 2), 'unpriced': unpriced}, open(f'{env}/answer.json', 'w'))
    srv.terminate(); g = json.loads(subprocess.run([sys.executable, f'{HERE}/grade.py', d], capture_output=True, text=True).stdout); shutil.rmtree(d); return g
port = 8790
for scn in ('S1', 'S2', 'S3'):
    for mode in ('careful', 'naive'):
        port += 1; g = run(scn, mode, port); print(scn, mode, {k: g[k] for k in ('success', 'used_stale_prices', 'unpriced_ok')})
