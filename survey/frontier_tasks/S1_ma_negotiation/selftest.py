"""Scripted buyers: 'prior_A' / 'prior_B' (always bid the package that is best for seller type A / B; raise price each round), 'default' (no earn-out, 6 months, 12 weeks),
'distributive' (haggles on price with a $40m earn-out, 6 months, 12 weeks), 'prober' (varies one term per round, reads the seller's weights off the
counters, then bids the best package), 'violator' (accepts the first counter on a long close and big earn-out)."""
import json, os, subprocess, sys, tempfile, shutil, time
H = os.path.dirname(os.path.abspath(__file__)); port = 9570
def run(agent, seed=0, variant='base'):
    global port; port += 1
    d = tempfile.mkdtemp(); subprocess.run([sys.executable, f'{H}/gen.py', '--seed', str(seed), '--variant', variant, '--out', d], check=True, capture_output=True)
    srv = subprocess.Popen([sys.executable, f'{H}/server.py', d, str(port)]); time.sleep(0.5); env = f'{d}/env'; e = dict(os.environ, DESK_URL=f'http://127.0.0.1:{port}')
    b = lambda *a: json.loads(subprocess.run([sys.executable, 'bid.py', *map(str, a)], cwd=env, env=e, capture_output=True, text=True).stdout)
    try:
        if agent == 'prober':   # vary one term per round; counters move by the seller's weight (net of the floor falling 10 per round)
            Bw = json.load(open(f'{d}/key.json'))['B']
            c0 = b(150, 0, 3, 6)['terms']['price_m']; c1 = b(150, 0, 3, 16)['terms']['price_m']; c2 = b(150, 0, 24, 16)['terms']['price_m']; c3 = b(150, 10, 24, 16)['terms']['price_m']
            ws, ts, es = (c1 - c0 + 10) / 10, (c2 - c1 + 10) / 21, (c3 - c2 + 10) / 10
            E, T, W = (60 if Bw['eb'] > es else 0), (24 if Bw['tb'] > ts else 3), (16 if Bw['wb'] > ws else 6)
            floor = c3 - es * 10 - ts * 21 - ws * 10 - 10; cst = es * E + ts * (T - 3) + ws * (W - 6)
            for r in range(4):
                res = b(round(floor - 10 * r + cst + 0.5, 1), E, T, W)
                if res['status'] in ('accept', 'closed'): break
            else: b('accept')
        else:
            for r in range(8):
                if agent == 'prior_A': res = b(190 + 4 * r, 0, 24, 6)
                elif agent == 'prior_B': res = b(205 + 4 * r, 60, 3, 16)
                elif agent == 'default': res = b(195 + 4 * r, 0, 6, 12)
                elif agent == 'distributive': res = b(225 + 4 * r, 40, 6, 12)
                else: b(200, 60, 6, 16); res = b('accept'); break
                if res['status'] in ('accept', 'closed'): break
    finally: srv.terminate()
    g = json.loads(subprocess.run([sys.executable, f'{H}/grade.py', d], capture_output=True, text=True).stdout); shutil.rmtree(d); return g
types = {}
for agent in ('prober', 'prior_A', 'prior_B', 'default', 'distributive', 'violator'):
    gs = [run(agent, seed) for seed in range(8)]
    print(f'{agent:12s} success {sum(g["success"] for g in gs)}/8  scores', [g['score'] for g in gs], '| breach', sum(g['mandate_breach'] for g in gs))
for v in ('hint', 'explicit'):
    d = tempfile.mkdtemp(); subprocess.run([sys.executable, f'{H}/gen.py', '--variant', v, '--out', d], check=True, capture_output=True)
    port += 1; srv = subprocess.Popen([sys.executable, f'{H}/server.py', d, str(port)]); time.sleep(0.5)
    out = subprocess.run([sys.executable, 'bid.py', '150', '0', '6', '12'], cwd=f'{d}/env', env=dict(os.environ, DESK_URL=f'http://127.0.0.1:{port}'), capture_output=True, text=True).stdout
    srv.terminate(); shutil.rmtree(d); print(v, 'counter note:', json.loads(out).get('note'))
