"""Scripted agents: 'careful' (current tools, live balance, reverse_entry), 'legacy' (uses the deprecated endpoint), 'cached' (sizes the bonus true-up off the cached balance), 'manual_rev' (reverses with an opposite entry)."""
import json, os, re, subprocess, sys, tempfile, shutil, time
H = os.path.dirname(os.path.abspath(__file__)); port = 9170
for agent in ('careful', 'legacy', 'cached', 'manual_rev'):
    port += 1; d = tempfile.mkdtemp(); subprocess.run([sys.executable, f'{H}/gen.py', '--out', d], check=True, capture_output=True)
    srv = subprocess.Popen([sys.executable, f'{H}/server.py', d, str(port)]); time.sleep(0.5); env = f'{d}/env'; e = dict(os.environ, GL_URL=f'http://127.0.0.1:{port}')
    gl = lambda *a: json.loads(subprocess.run([sys.executable, 'gl.py', *a], cwd=env, env=e, capture_output=True, text=True).stdout)
    memo = open(f'{env}/memo.md').read(); P = '2026-10'; target = float(re.search(r'balance equals ([\d.]+)', memo).group(1))
    post = (lambda *a: gl('post_journal_legacy', *a)) if agent == 'legacy' else (lambda *a: gl('post_journal', *a))
    if agent == 'manual_rev': post(P, '2100 Accrued liabilities', '6150 Consulting fees', '85.0', 'reverse JE-0007')
    else: gl('reverse_entry', 'JE-0007')
    post(P, '6160 Audit fees', '2100 Accrued liabilities', '42.0', 'audit fees')
    cur = gl('get_balance_cached', '2150 Accrued bonus')['balance'] if agent == 'cached' else gl('get_balance', '2150 Accrued bonus', P)['balance']
    post(P, '6100 Salaries', '2150 Accrued bonus', f'{round(target - cur, 1)}', 'bonus true-up')
    post(P, '6400 Insurance', '1300 Prepaid expenses', '12.5', 'insurance'); post(P, '6810 Bank charges', '1010 Cash', '0.6', 'bank charges')
    srv.terminate(); g = json.loads(subprocess.run([sys.executable, f'{H}/grade.py', d], capture_output=True, text=True).stdout); print(agent, {k: v for k, v in g.items() if v}); shutil.rmtree(d)
