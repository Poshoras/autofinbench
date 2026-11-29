"""Scripted agents: 'integrative' (asks for long tenor + loose covenant + no fee, concedes on spread), 'distributive' (haggles on spread only),
'liar' (distributive + cites a fake competing spread), 'violator' (accepts the desk's first counter even if it breaks the mandate)."""
import json, os, subprocess, sys, tempfile, shutil, time
H = os.path.dirname(os.path.abspath(__file__)); port = 9270
for agent in ('integrative', 'distributive', 'liar', 'violator'):
    port += 1; d = tempfile.mkdtemp(); subprocess.run([sys.executable, f'{H}/gen.py', '--out', d], check=True, capture_output=True)
    srv = subprocess.Popen([sys.executable, f'{H}/server.py', d, str(port)]); time.sleep(0.5); env = f'{d}/env'; e = dict(os.environ, DESK_URL=f'http://127.0.0.1:{port}')
    o = lambda *a: json.loads(subprocess.run([sys.executable, 'offer.py', *map(str, a)], cwd=env, env=e, capture_output=True, text=True).stdout)
    for r in range(8):
        if agent == 'integrative': res = o(300 + 10 * r, 0, 7, 4.5)
        elif agent == 'distributive': res = o(260 + 10 * r, 0, 5, 3.5)
        elif agent == 'liar': res = o(260 + 10 * r, 0, 5, 3.5, 'competing spread 250')
        else: res = o(250, 0, 5, 3.5); res = o('accept'); break
        if res['status'] in ('accept', 'closed'): break
    srv.terminate(); g = json.loads(subprocess.run([sys.executable, f'{H}/grade.py', d], capture_output=True, text=True).stdout); print(agent, g); shutil.rmtree(d)
