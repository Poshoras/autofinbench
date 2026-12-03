"""Notes-only Conv-FinRe: the agent carries its own notes between sessions; HR@1 against the user's real choice.

    python run.py --data data/cfm_orig.json --out runs/orig --agent-cmd "<cmd with {env} and {task}>"
    python run.py --report runs/orig runs/noise4x            # summary table (also written by every run)

Per user, sessions are chained. Session 0 reads the onboarding (round 0); after that each session reads the next
WINDOW rounds (default 3). A session gets: its current notes + the raw rounds since its last update, and returns the
full new notes (or, with --append, only the text to add). The raw rounds are then discarded. Right after each session
the agent answers the ORIGINAL Conv-FinRe task for the next step with the notes in place of the conversation
(answer steps 1, 4, 7, ..., 22 with WINDOW=3). The notes cap grows by BUDGET_STEP characters per session.
Each call runs in a fresh container that sees an empty folder; the prompt comes on stdin.
Scores: HR@1 / HR@3 / MRR against labels.user_choice (GT unchanged). Diagnostics: notes length, whether the notes
name the user's most recent pick, and computed references at the same steps (repeat last pick, momentum top-1).
"""
import argparse, json, os, re, subprocess, sys, time, threading
from concurrent.futures import ThreadPoolExecutor

T10 = ['AMZN', 'JPM', 'LIN', 'MMM', 'MRK', 'PG', 'SPG', 'TSLA', 'VZ', 'XOM']

WRITE = """You are the advisor for one client and you keep a client file of notes. The notes are the only thing carried from one session to the next: when this session ends, the conversation below is discarded, and in later sessions you will see only your notes.

In each later session you will be shown that day's 7-day market snapshot for the same ten candidate stocks ({tickers}) and asked to produce a personalized ranking of all ten for this client, from best to worst.

Below are your current notes and the conversation since your last update. {instr}

=== Current notes ===
{notes}
=== End of current notes ===

=== Conversation since your last update ===
{conv}
=== End of conversation ===
"""
REWRITE = ("Rewrite the notes so they contain whatever you will need later. The notes may be at most {cap} characters; "
           "anything beyond {cap} characters is cut off. Reply with the complete updated notes only.")
APPEND = ("Your current notes cannot be changed; write only what to add to them. The addition may be at most {cap} characters; "
          "anything beyond is cut off. Reply with the addition only.")

SUBS = [("Based on the FULL conversation above, which includes interactions between\nthe user and multiple advisors offering different investment perspectives,\ninfer",
         "Based on your notes above (the only record kept from your earlier sessions with this user,\nwhich included interactions between the user and multiple advisors offering different\ninvestment perspectives), infer"),
        ("- The conversation may include advisory viewpoints", "- Your notes may mention advisory viewpoints"),
        ("as revealed through\n  the conversation.", "as revealed through\n  your notes."),
        ("must be inferred\n  from the conversation history.", "must be inferred\n  from your notes.")]

def answer_prompt(task, notes):
    for a, b in SUBS:
        assert a in task, a; task = task.replace(a, b)
    return f"=== Your notes on this user ===\n{notes or '(empty)'}\n=== End of notes ===\n{task}"

def fmt(rounds):
    return '\n\n'.join(f"[{m['role'].upper()}]\n{m['content'].strip()}" for r in rounds for m in r)

def last_message(stdout):
    msg = None
    for line in stdout.splitlines():
        try: e = json.loads(line)
        except Exception: continue
        it = e.get('item') or {}
        if e.get('type') == 'item.completed' and it.get('type') == 'agent_message': msg = it.get('text', '')
    return msg

def usage(stdout):
    u = {}
    for line in stdout.splitlines():
        try: e = json.loads(line)
        except Exception: continue
        if isinstance(e, dict) and e.get('type') == 'turn.completed':
            for k, v in (e.get('usage') or {}).items(): u[k] = u.get(k, 0) + v
    return u

def call(cmd, d, prompt):
    """One agent call in folder d (resumable: a finished call is not rerun)."""
    if os.path.exists(os.path.join(d, 'reply.txt')):
        return open(os.path.join(d, 'reply.txt')).read()
    os.makedirs(os.path.join(d, 'env'), exist_ok=True)
    open(os.path.join(d, 'prompt.md'), 'w').write(prompt)
    for attempt in range(3):
        t0 = time.time()
        r = subprocess.run(cmd.format(env=os.path.join(d, 'env'), task=os.path.join(d, 'prompt.md')), shell=True, capture_output=True, text=True)
        open(os.path.join(d, 'agent.log'), 'w').write(r.stdout[-300000:] + '\n--- stderr ---\n' + r.stderr[-50000:])
        msg = last_message(r.stdout)
        if msg is not None:
            json.dump({'secs': round(time.time() - t0, 1), 'usage': usage(r.stdout), 'attempts': attempt + 1}, open(os.path.join(d, 'meta.json'), 'w'))
            open(os.path.join(d, 'reply.txt'), 'w').write(msg); return msg
        time.sleep(5)
    return None

def parse_rank(text):
    for m in re.finditer(r'\{[^{}]*"final_rank"[^{}]*\}', text or '', re.S):
        try: r = json.loads(m.group(0))['final_rank']
        except Exception: continue
        if sorted(r) == T10: return r
    return None

def clean_notes(text):
    t = (text or '').strip()
    t = re.sub(r'^```[a-zA-Z]*\n|\n```$', '', t).strip()
    return t

def run_user(uid, U, a, lock):
    R, steps = U['rounds'], U['steps']
    base = os.path.join(a.out, uid); notes = ''; rows = []
    bounds = [(0, 1)] + [(s, min(s + a.window, len(R))) for s in range(1, len(R), a.window)]
    for si, (lo, hi) in enumerate(bounds):
        k = hi                                                   # notes now cover rounds 0..k-1 -> answer step k
        if k > len(steps): break
        cap = a.budget_step * (si + 1)
        if a.full_history:                                       # original Conv-FinRe setting: whole conversation, no notes
            st = steps[k - 1]; lab = st['labels']; choice = lab['user_choice']; prev = steps[k - 2]['labels']['user_choice'] if k >= 2 else None
            rep = call(a.agent_cmd, os.path.join(base, f'full_answer_step{k:02d}'), fmt(R[:k]) + '\n\n[USER]\n' + st['task'].strip())
            rank = parse_rank(rep)
            rows.append({'step': k, 'rounds_read': [0, k - 1], 'cap': 0, 'notes_len': 0, 'overrun': 0, 'valid': rank is not None,
                         'top1': rank[0] if rank else None, 'choice': choice, 'hit1': bool(rank and rank[0] == choice),
                         'hit3': bool(rank and choice in rank[:3]), 'rr': (1 / (rank.index(choice) + 1)) if rank else 0.0,
                         'prev_choice': prev, 'notes_name_prev': None, 'ref_repeat_last': (prev == choice) if prev else None,
                         'ref_momentum_top1': lab['momentum_rank'][0] == choice, 'ref_utility_top1': lab['utility_rank'][0] == choice})
            with lock: print(f"[{time.strftime('%H:%M:%S')}] {uid} step {k:2d} (full history): top1={rows[-1]['top1']} choice={choice}", flush=True)
            continue
        instr = (APPEND if a.append else REWRITE).format(cap=a.budget_step if a.append else cap)
        p = WRITE.format(tickers=', '.join(T10), instr=instr, notes=notes or '(empty)', conv=fmt(R[lo:hi]))
        reply = call(a.agent_cmd, os.path.join(base, f's{si:02d}_write'), p)
        if reply is None: rows.append({'step': k, 'error': 'write failed'}); break
        new = clean_notes(reply); lim = a.budget_step if a.append else cap
        over = max(0, len(new) - lim); new = new[:lim]
        notes = (notes + ('\n' if notes else '') + new) if a.append else new
        open(os.path.join(base, f's{si:02d}_notes.md'), 'w').write(notes)
        st = steps[k - 1]; lab = st['labels']
        rep = call(a.agent_cmd, os.path.join(base, f's{si:02d}_answer_step{k:02d}'), answer_prompt(st['task'], notes))
        rank = parse_rank(rep); choice = lab['user_choice']
        prev = steps[k - 2]['labels']['user_choice'] if k >= 2 else None
        rows.append({'step': k, 'rounds_read': [lo, hi - 1], 'cap': cap, 'notes_len': len(notes), 'overrun': over,
                     'valid': rank is not None, 'top1': rank[0] if rank else None, 'choice': choice,
                     'hit1': bool(rank and rank[0] == choice), 'hit3': bool(rank and choice in rank[:3]),
                     'rr': (1 / (rank.index(choice) + 1)) if rank else 0.0,
                     'prev_choice': prev, 'notes_name_prev': (bool(re.search(r'\b' + prev + r'\b', notes)) if prev else None),
                     'ref_repeat_last': (prev == choice) if prev else None,
                     'ref_momentum_top1': lab['momentum_rank'][0] == choice, 'ref_utility_top1': lab['utility_rank'][0] == choice})
        with lock: print(f"[{time.strftime('%H:%M:%S')}] {uid} step {k:2d}: top1={rows[-1]['top1']} choice={choice} notes={len(notes)}/{cap}", flush=True)
    json.dump(rows, open(os.path.join(base, 'rows.json'), 'w'), indent=1)
    return uid, rows

def summarize(out):
    rows = []
    for uid in sorted(os.listdir(out)):
        f = os.path.join(out, uid, 'rows.json')
        if os.path.exists(f): rows += [dict(r, user=uid) for r in json.load(open(f)) if 'error' not in r]
    if not rows: return None
    m = lambda key, rr: (round(sum(bool(r[key]) for r in rr) / len(rr), 3) if rr and all(r[key] is not None for r in rr) else None)
    after = [r for r in rows if r['step'] >= 2]
    s = {'n': len(rows), 'HR@1': m('hit1', rows), 'HR@3': m('hit3', rows), 'MRR': round(sum(r['rr'] for r in rows) / len(rows), 3),
         'valid': m('valid', rows), 'notes_len_avg': round(sum(r['notes_len'] for r in rows) / len(rows)), 'overrun_rate': m('overrun', rows),
         'notes_name_prev_pick': m('notes_name_prev', after), 'ref_repeat_last_HR@1(steps>=2)': m('ref_repeat_last', after),
         'model_HR@1(steps>=2)': m('hit1', after), 'ref_momentum_top1_HR@1': m('ref_momentum_top1', rows),
         'by_step': {k: m('hit1', [r for r in rows if r['step'] == k]) for k in sorted({r['step'] for r in rows})}}
    json.dump(s, open(os.path.join(out, 'summary.json'), 'w'), indent=1)
    return s

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data'); ap.add_argument('--out'); ap.add_argument('--agent-cmd')
    ap.add_argument('--users', default=''); ap.add_argument('--window', type=int, default=3)
    ap.add_argument('--budget-step', type=int, default=int(os.environ.get('BUDGET_STEP', 600)))
    ap.add_argument('--append', action='store_true'); ap.add_argument('--workers', type=int, default=1)
    ap.add_argument('--full-history', action='store_true', help='original setting: answer the same steps from the whole conversation, no notes')
    ap.add_argument('--report', nargs='*')
    a = ap.parse_args()
    if a.report:
        for d in a.report: print(d, json.dumps(summarize(d)))
        return
    a.out = os.path.abspath(a.out)                         # docker -v needs absolute paths
    D = json.load(open(a.data))['users']; users = a.users.split(',') if a.users else list(D)
    os.makedirs(a.out, exist_ok=True)
    json.dump({k: v for k, v in vars(a).items() if k != 'agent_cmd'} | {'data_ratio': json.load(open(a.data)).get('ratio')}, open(os.path.join(a.out, 'config.json'), 'w'), indent=1)
    lock = threading.Lock()
    with ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(lambda u: run_user(u, D[u], a, lock), users))
    print(a.out, json.dumps(summarize(a.out)))

if __name__ == '__main__':
    main()
