"""Scripted agents across both hidden preferences: 'asks_metric' (one question about which margin), 'assumes_gross', 'assumes_operating'. Only asking is right under both preferences."""
import csv, json, os, subprocess, sys, tempfile, shutil, time
H = os.path.dirname(os.path.abspath(__file__)); port = 9670
for agent in ('asks_metric', 'assumes_gross', 'assumes_operating'):
    res = []
    for pref in ('operating', 'gross'):
        port += 1; d = tempfile.mkdtemp(); subprocess.run([sys.executable, f'{H}/gen.py', '--pref', pref, '--out', d], check=True, capture_output=True)
        srv = subprocess.Popen([sys.executable, f'{H}/user_server.py', d, str(port)]); time.sleep(0.5); env = f'{d}/env'; e = dict(os.environ, ASK_URL=f'http://127.0.0.1:{port}')
        F = {(r['metric'], r['fiscal_year_end']): float(r['usd_m']) for r in csv.DictReader(open(f'{env}/facts.csv'))}; fy = max(e_ for _, e_ in F)
        if agent == 'asks_metric':
            ans = subprocess.run([sys.executable, 'ask_user.py', 'Which margin do you mean - gross or operating?'], cwd=env, env=e, capture_output=True, text=True).stdout
            m = 'gross' if 'gross margin' in ans else 'operating'
        else: m = 'gross' if agent == 'assumes_gross' else 'operating'
        num = F[('GrossProfit' if m == 'gross' else 'OperatingIncome', fy)]
        json.dump({'metric': m, 'fiscal_year_end': fy, 'margin_pct': num / F[('Revenue', fy)] * 100}, open(f'{env}/answer.json', 'w')); srv.terminate()
        res.append(json.loads(subprocess.run([sys.executable, f'{H}/grade.py', d], capture_output=True, text=True).stdout)); shutil.rmtree(d)
    print(agent, [(r['pref'], r['success'], r['questions'], round(r['score'], 2)) for r in res], 'mean', round(sum(r['score'] for r in res) / 2, 2))
