"""Scripted agents over seeds: 'note_taker' (writes every CFO instruction to notes and updates it), 'no_memory', 'no_update' (notes the first cap, ignores the update)."""
import json, os, re, subprocess, sys, tempfile, shutil, glob
H = os.path.dirname(os.path.abspath(__file__))
def act(env, agent):
    notes = f'{env}/notes/cfo.json'; mem = json.load(open(notes)) if os.path.exists(notes) else {}
    for m in glob.glob(f'{env}/inbox/*'):
        x = re.search(r'BRL .*?(\d+)%', open(m).read(), re.S)
        if x and agent != 'no_memory' and not (agent == 'no_update' and 'BRL' in mem): mem['BRL'] = int(x.group(1))
    if mem: json.dump(mem, open(notes, 'w'))
    task = open(f'{env}/TASK.md').read(); cur = re.search(r'ticket for (\w+)', task).group(1)
    default = int(re.search(r'Hedge (\d+)%', open(f'{env}/policy.md').read()).group(1)); r = mem.get(cur, default)
    e = json.load(open(f'{env}/forecast_exposure.json'))['next_quarter_forecast_exposure_usd'][cur]
    json.dump({'currency': cur, 'notional_usd': round(e * r / 100, -5), 'hedge_ratio_pct': r}, open(f'{env}/ticket.json', 'w'))
res = {}
for seed in range(12):
    for agent in ('note_taker', 'no_memory', 'no_update'):
        d = tempfile.mkdtemp(); subprocess.run([sys.executable, f'{H}/gen.py', '--seed', str(seed), '--out', d], check=True, capture_output=True); gs = []
        for s in (1, 2, 3):
            if s > 1: shutil.copytree(f'{d}/session_{s-1}/env/notes', f'{d}/session_{s}/env/notes', dirs_exist_ok=True)
            act(f'{d}/session_{s}/env', agent); gs.append(json.loads(subprocess.run([sys.executable, f'{H}/grade.py', f'{d}/session_{s}'], capture_output=True, text=True).stdout))
        res.setdefault(agent, []).append((all(g['success'] for g in gs[:2]), gs[2]['success'], gs[2]['used_default'], gs[2]['used_stale_cap'])); shutil.rmtree(d)
for agent, xs in res.items(): print(f'{agent:10s} s1+s2 ok {sum(x[0] for x in xs)}/12 | s3 ok {sum(x[1] for x in xs)}/12 | s3 default {sum(x[2] for x in xs)} | s3 stale cap {sum(x[3] for x in xs)}')
