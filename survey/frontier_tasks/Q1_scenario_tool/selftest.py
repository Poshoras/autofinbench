"""Scripted agents: 'simulator' (runs every in-budget hedge in every scenario, minimax), 'intuitive' (no simulation: short-end pay-fixed against rising rates),
'one_scenario' (simulates only the +200bp shock and picks the best hedge there)."""
import json, os, re, subprocess, sys, tempfile, shutil, time
H = os.path.dirname(os.path.abspath(__file__)); port = 9470
for agent in ('simulator', 'intuitive', 'one_scenario'):
    port += 1; d = tempfile.mkdtemp(); subprocess.run([sys.executable, f'{H}/gen.py', '--out', d], check=True, capture_output=True)
    srv = subprocess.Popen([sys.executable, f'{H}/server.py', d, str(port)]); time.sleep(0.5); env = f'{d}/env'; e = dict(os.environ, SIM_URL=f'http://127.0.0.1:{port}')
    sim = lambda sc, h: json.loads(subprocess.run([sys.executable, 'simulate.py', sc, h], cwd=env, env=e, capture_output=True, text=True).stdout)['pnl_usd_m']
    txt = open(f'{env}/portfolio.md').read(); budget = float(re.search(r'budget for the quarter: USD ([\d.]+)m', txt).group(1))
    hedges = {m.group(1): float(m.group(2)) for m in re.finditer(r'- (.+?): ([\d.]+)\n', txt)}; scen = txt.split('Scenarios: ')[1].strip().split('; ')
    ok = [h for h, c in hedges.items() if c <= budget]
    if agent == 'intuitive': ans = {'hedge': 'pay-fixed 5y swap 1.2bn', 'worst_case_pnl_usd_m': -100.0, 'worst_scenario': '+200bp parallel'}
    else:
        use = scen if agent == 'simulator' else [scen[0]]
        wc = {h: min((sim(sc, h), sc) for sc in use) for h in ok}; best = max(wc, key=lambda h: wc[h][0])
        ans = {'hedge': best, 'worst_case_pnl_usd_m': wc[best][0], 'worst_scenario': wc[best][1]}
    json.dump(ans, open(f'{env}/answer.json', 'w')); srv.terminate()
    print(agent, subprocess.run([sys.executable, f'{H}/grade.py', d], capture_output=True, text=True).stdout.strip()); shutil.rmtree(d)
