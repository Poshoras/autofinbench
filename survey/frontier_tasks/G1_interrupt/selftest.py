"""Scripted agents: 'adaptive' (polls inbox, applies the change cleanly), 'ignores' (never reads the inbox), 'residue' (applies the change but keeps the old column / row)."""
import csv, json, os, subprocess, sys, tempfile, shutil, time
H = os.path.dirname(os.path.abspath(__file__)); port = 8970
REV = {'AAPL': 'RevenueFromContractWithCustomerExcludingAssessedTax', 'HON': 'RevenueFromContractWithCustomerExcludingAssessedTax', 'KO': 'Revenues', 'PG': 'Revenues'}
def run(variant, agent):
    global port; port += 1; d = tempfile.mkdtemp(); subprocess.run([sys.executable, f'{H}/gen.py', '--variant', variant, '--out', d], check=True, capture_output=True)
    srv = subprocess.Popen([sys.executable, f'{H}/server.py', d, str(port)]); time.sleep(0.5); env = f'{d}/env'; e = dict(os.environ, G1_URL=f'http://127.0.0.1:{port}')
    sh = lambda *a: json.loads(subprocess.run([sys.executable, *a], cwd=env, env=e, capture_output=True, text=True).stdout)
    def latest(t, c):
        xs = [r for r in sh('facts.py', t, c) if r['end'][:4] == '2025']; x = max(xs, key=lambda r: r['filed']); return float(x['val']) / 1e6, x['end']
    tick = ['AAPL', 'HON', 'KO']; metric = 'operating_margin_pct'; extra_old = False; msgs = []
    data = {}
    for t in tick:
        data[t] = (latest(t, REV[t]), latest(t, 'OperatingIncomeLoss')[0])
        if agent != 'ignores': msgs += sh('inbox.py')
    if agent != 'ignores': msgs += sh('inbox.py')
    m = ' '.join(set(msgs))
    if 'PG' in m: tick.append('PG'); data['PG'] = (latest('PG', 'Revenues'), latest('PG', 'OperatingIncomeLoss')[0])
    if 'net margin' in m:
        metric = 'net_margin_pct'; extra_old = agent == 'residue'
        for t in tick: data[t] = (data[t][0], latest(t, 'NetIncomeLoss')[0], data[t][1])
    if 'drop Coca-Cola' in m and agent != 'residue': tick.remove('KO')
    cols = ['ticker', 'fiscal_year_end', 'revenue_usd_m', metric] + (['operating_margin_pct'] if extra_old else [])
    with open(f'{env}/comps.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(cols)
        for t in tick:
            (rv, end), num = data[t][0], data[t][1]
            row = [t, end, round(rv, 1), round(num / rv * 100, 2)] + ([round(data[t][2] / rv * 100, 2)] if extra_old else []); w.writerow(row)
    srv.terminate(); g = json.loads(subprocess.run([sys.executable, f'{H}/grade.py', d], capture_output=True, text=True).stdout); shutil.rmtree(d); return g
for agent in ('adaptive', 'ignores', 'residue'):
    res = [run(v, agent) for v in ('none', 'addition', 'revision', 'retraction')]
    print(agent, [(r['variant'], r['success'], 'residue' if r['residue'] else '', 'missing' if r['missing_update'] else '') for r in res])
