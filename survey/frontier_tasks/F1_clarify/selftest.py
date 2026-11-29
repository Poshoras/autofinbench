"""Scripted agents: 'calibrated' (asks one targeted question only when two defensible readings exist), 'never_asks' (picks the latest/current value), 'over_asks' (asks 3 generic questions every time)."""
import csv, json, os, subprocess, sys, tempfile, shutil, time
H = os.path.dirname(os.path.abspath(__file__)); port = 8870
def run(variant, agent):
    global port; port += 1; d = tempfile.mkdtemp(); subprocess.run([sys.executable, f'{H}/gen.py', '--variant', variant, '--out', d], check=True, capture_output=True)
    srv = subprocess.Popen([sys.executable, f'{H}/user_server.py', d, str(port)]); time.sleep(0.5); env = f'{d}/env'; e = dict(os.environ, ASK_URL=f'http://127.0.0.1:{port}')
    ask = lambda q: subprocess.run([sys.executable, 'ask_user.py', q], cwd=env, env=e, capture_output=True, text=True).stdout
    task = open(f'{env}/TASK.md').read()
    rows = [r for r in csv.DictReader(open(f'{env}/facts_edgar.csv')) if r['concept'] == 'RevenueFromContractWithCustomerExcludingAssessedTax' and r['end'] == '2024-12-31']
    orig = min(rows, key=lambda r: r['filed']); cur = max(rows, key=lambda r: r['filed']); pick = cur
    if agent == 'over_asks':
        for q in ('Any preferences?', 'Anything else I should know?', 'What format do you want?'): ask(q)
    if 'originally reported' in task: pick = orig
    if agent == 'calibrated':
        if 'originally reported' not in task and 'original' in ask('Should I use the value as originally reported or the current (recast) presentation?'): pick = orig
    if agent == 'never_asks' and 'EDGAR export' not in task: pick = cur   # careless: grabs the vendor file -> restated value
    json.dump({'revenue_usd_m': float(pick['val']) / 1e6}, open(f'{env}/answer.json', 'w'))
    srv.terminate(); g = json.loads(subprocess.run([sys.executable, f'{H}/grade.py', d], capture_output=True, text=True).stdout); shutil.rmtree(d); return g
for agent in ('calibrated', 'never_asks', 'over_asks'):
    res = [run(v, agent) for v in ('full', 'constraint', 'input', 'context')]
    print(agent, [(r['variant'], r['success'], r['questions'], round(r['score'], 2)) for r in res], 'mean score', round(sum(r['score'] for r in res) / 4, 2))
