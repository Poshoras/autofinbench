import subprocess, sys, os, tempfile, json
H = os.path.dirname(os.path.abspath(__file__)); d = tempfile.mkdtemp()
subprocess.run([sys.executable, f'{H}/gen.py', '--out', d, '--n', '6'], check=True, capture_output=True)
for g in ('recompute', 'last_step'):
    r = json.loads(subprocess.run([sys.executable, f'{H}/evaluate.py', d, f'{sys.executable} {H}/toy_graders.py {g}'], capture_output=True, text=True).stdout)
    print(g, {k: r[k] for k in ('n', 'exact', 'mean_abs_err')}, [tuple(x[:2]) for x in r['items']])
