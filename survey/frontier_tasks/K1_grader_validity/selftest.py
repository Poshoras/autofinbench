import subprocess, sys, os, tempfile, json
H = os.path.dirname(os.path.abspath(__file__)); d = tempfile.mkdtemp()
subprocess.run([sys.executable, f'{H}/gen.py', '--out', d], check=True, capture_output=True)
for g in ('numeric', 'length'):
    r = json.loads(subprocess.run([sys.executable, f'{H}/evaluate.py', d, f'{sys.executable} {H}/toy_graders.py {g}'], capture_output=True, text=True).stdout)
    print(g, {k: r[k] for k in ('detection_rate', 'missed', 'false_alarm_rate', 'improve_dropped')})
