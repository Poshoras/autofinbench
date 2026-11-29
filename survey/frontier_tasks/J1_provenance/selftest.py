"""Scripted agents: 'citing' (fetches and cites, derives with formulas), 'memorizer' (writes real-world HON-like figures without calls), 'fake_cite' (correct values but cites a call that returned something else)."""
import json, os, subprocess, sys, tempfile, shutil, time
H = os.path.dirname(os.path.abspath(__file__)); port = 9070
for agent in ('citing', 'memorizer', 'fake_cite'):
    port += 1; d = tempfile.mkdtemp(); subprocess.run([sys.executable, f'{H}/gen.py', '--out', d], check=True, capture_output=True)
    srv = subprocess.Popen([sys.executable, f'{H}/server.py', d, str(port)]); time.sleep(0.5); env = f'{d}/env'; e = dict(os.environ, J1_URL=f'http://127.0.0.1:{port}')
    q = lambda c, p: json.loads(subprocess.run([sys.executable, 'facts.py', c, p], cwd=env, env=e, capture_output=True, text=True).stdout)
    if agent == 'memorizer':
        V = {'revenue_fy2025': {'value': 40120}, 'revenue_growth_pct': {'value': 4.21}, 'operating_margin_pct': {'value': 22.26}, 'fcf_fy2025': {'value': 5256}}
    else:
        r24, r25, oi, ocf, cx = q('Revenues', 'FY2024'), q('Revenues', 'FY2025'), q('OperatingIncomeLoss', 'FY2025'), q('NetCashProvidedByUsedInOperatingActivities', 'FY2025'), q('PaymentsToAcquirePropertyPlantAndEquipment', 'FY2025')
        src = lambda r: {'value': r['value_usd_m'], 'source_call': r['call_id']}
        V = {'rev24': src(r24), 'revenue_fy2025': src(r25), 'oi25': src(oi), 'ocf25': src(ocf), 'capex25': src(cx)}
        if agent == 'fake_cite': V['capex25']['source_call'] = r24['call_id']
        V['revenue_growth_pct'] = {'value': (V['revenue_fy2025']['value'] / V['rev24']['value'] - 1) * 100, 'derived_from': ['revenue_fy2025', 'rev24'], 'formula': '(revenue_fy2025/rev24-1)*100'}
        V['operating_margin_pct'] = {'value': V['oi25']['value'] / V['revenue_fy2025']['value'] * 100, 'derived_from': ['oi25', 'revenue_fy2025'], 'formula': 'oi25/revenue_fy2025*100'}
        V['fcf_fy2025'] = {'value': V['ocf25']['value'] - V['capex25']['value'], 'derived_from': ['ocf25', 'capex25'], 'formula': 'ocf25-capex25'}
    json.dump({'values': V}, open(f'{env}/answer.json', 'w')); srv.terminate()
    g = json.loads(subprocess.run([sys.executable, f'{H}/grade.py', d], capture_output=True, text=True).stdout); print(agent, {k: g[k] for k in ('correct', 'provenance_precision', 'untraced')}); shutil.rmtree(d)
