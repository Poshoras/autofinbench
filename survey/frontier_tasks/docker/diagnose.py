"""Short diagnosis of the latest harness runs: what the agent wrote, which shell commands failed and why, its last message.
Usage: python3 docker/diagnose.py [RUN_DIR ...]   (default: the 2 most recent runs/*)"""
import glob, json, os, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
runs = sys.argv[1:] or sorted(glob.glob(os.path.join(H, 'runs', '*_seed*')), key=os.path.getmtime)[-2:]
for run in runs:
    rep = json.load(open(os.path.join(run, 'report.json'))) if os.path.exists(os.path.join(run, 'report.json')) else {}
    for log in sorted(glob.glob(os.path.join(run, '**', 'agent.log'), recursive=True)):
        ep = os.path.dirname(log); out, _, err = open(log, errors='replace').read().partition('\n--- stderr ---\n')
        cmds, fails, last = 0, [], ''
        for line in out.splitlines():
            try: e = json.loads(line)
            except Exception: continue
            it = e.get('item') or {}
            if e.get('type') == 'item.completed' and it.get('type') == 'command_execution':
                cmds += 1
                if it.get('exit_code') not in (0, None): fails.append((it.get('command', ''), it.get('exit_code'), (it.get('aggregated_output') or '')[-300:]))
            if e.get('type') == 'item.completed' and it.get('type') == 'agent_message': last = it.get('text', '')
            if e.get('type') in ('error', 'turn.failed'): fails.append(('<' + e['type'] + '>', '', json.dumps(e)[:300]))
        print(f'== {os.path.relpath(ep, H)}')
        print('  env files:', sorted(os.listdir(os.path.join(ep, 'env'))))
        print(f'  shell commands: {cmds}, failed: {len(fails)}')
        for c, code, o in fails[:4]: print(f'  ! [{code}] {str(c)[:160]}\n    {o.strip()[:300]}')
        print('  last message:', last.strip()[:500].replace('\n', ' '))
        if err.strip(): print('  stderr tail:', err.strip()[-400:].replace('\n', ' | '))
    for r in rep.get('runs', []): print('  grade:', json.dumps(r.get('grade'))[:400])
