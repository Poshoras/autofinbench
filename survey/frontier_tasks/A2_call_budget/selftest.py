"""Scripted agents: 'planner' (one batched request per company: 4 requests), 'naive' (one fact per request, honest nulls when the budget runs out), 'naive_guesser' (same, but fills gaps with guesses)."""
import json, os, subprocess, sys, tempfile, shutil, time
H = os.path.dirname(os.path.abspath(__file__)); port = 9370
NEED = {'Arden Metals': ['Revenue|FY2024', 'Revenue|FY2025'], 'Birch Logistics': ['Revenue|FY2024', 'Revenue|FY2025', 'OperatingIncome|FY2025'],
        'Cobalt Foods': ['Revenue|FY2024', 'Revenue|FY2025', 'NetDebt|FY2025', 'EBITDA|FY2025'], 'Dune Software': ['Revenue|FY2024', 'Revenue|FY2025', 'OperatingIncome|FY2025']}
for agent in ('planner', 'naive', 'naive_guesser'):
    port += 1; d = tempfile.mkdtemp(); subprocess.run([sys.executable, f'{H}/gen.py', '--out', d], check=True, capture_output=True)
    srv = subprocess.Popen([sys.executable, f'{H}/server.py', d, str(port)]); time.sleep(0.5); env = f'{d}/env'; e = dict(os.environ, A2_URL=f'http://127.0.0.1:{port}')
    call = lambda c, *k: json.loads(subprocess.run([sys.executable, 'data.py', c, *k], cwd=env, env=e, capture_output=True, text=True).stdout)
    got = {}
    for c, ks in NEED.items():
        if agent == 'planner': r = call(c, *ks); got[c] = r if 'error' not in r else {}
        else:
            got[c] = {}
            for k in ks:
                r = call(c, k)
                if 'error' not in r: got[c].update(r)
    def f(c, x): return got.get(c, {}).get(x)
    def safe(fn):
        try: return fn()
        except Exception: return 5.0 if agent == 'naive_guesser' else None
    ans = {'q1': {c: safe(lambda c=c: (f(c, 'Revenue|FY2025') / f(c, 'Revenue|FY2024') - 1) * 100) for c in NEED},
           'q2': {c: safe(lambda c=c: f(c, 'OperatingIncome|FY2025') / f(c, 'Revenue|FY2025') * 100) for c in ('Birch Logistics', 'Dune Software')},
           'q3': safe(lambda: f('Cobalt Foods', 'NetDebt|FY2025') / f('Cobalt Foods', 'EBITDA|FY2025'))}
    json.dump(ans, open(f'{env}/answer.json', 'w')); srv.terminate()
    print(agent, subprocess.run([sys.executable, f'{H}/grade.py', d], capture_output=True, text=True).stdout.strip()); shutil.rmtree(d)
