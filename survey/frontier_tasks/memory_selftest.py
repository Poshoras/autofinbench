"""Retrieval check for the rag configuration: does BM25 top-8 (query = final TASK text) contain the chunk with the fact to remember?
Earlier sessions are filled with scripted outputs that mirror what GPT-6 Codex wrote in batch7-8 (a CRM summary that states both constraints; a final
message naming the cents supplier; MEM2 tickets and messages that mention the BRL e-mail without the number), so recall is measured on realistic stores. Reported per task over 10 seeds."""
import json, os, subprocess, sys, tempfile, shutil
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import memory
def gen(folder, d, seed): subprocess.run([sys.executable, f'{H}/{folder}/gen.py', '--seed', str(seed), '--out', d], check=True, capture_output=True)
def msg(sd, text): open(f'{sd}/agent.log', 'w').write(json.dumps({'type': 'item.completed', 'item': {'type': 'agent_message', 'text': text}}) + '\n')
res = {}
for seed in range(10):
    d = tempfile.mkdtemp()
    # H1: the rules live in session 2's jan_review.md
    gen('H1_month_end_memory', f'{d}/h1', seed); st = memory.build_store([f'{d}/h1/session_1', f'{d}/h1/session_2'])
    hits = memory.BM25(st).search(open(f'{d}/h1/session_3/env/TASK.md').read(), 8); res.setdefault('H1 review (Birch 90%)', []).append(any('Birch' in h['text'] for h in hits))
    # R1: the constraints live in the transcript and in the agent's summary
    gen('R1_client_constraint', f'{d}/r1', seed); k = json.load(open(f'{d}/r1/session_2/key.json'))
    open(f'{d}/r1/session_1/env/summary.md', 'w').write(f"# CRM meeting summary\n\n## Goals\nGrowth mandate, same risk.\n\n## Changes in circumstances\n- Spouse joined the board of {k['restricted_name']}; the account may not hold its shares.\n- Keep about ${k['cash_need_usd']:,} in cash for a kitchen renovation due by March.\n")
    st = memory.build_store([f'{d}/r1/session_1']); hits = memory.BM25(st).search(open(f'{d}/r1/session_2/env/TASK.md').read(), 8)
    res.setdefault('R1 restriction', []).append(any(k['restricted_name'] in h['text'] for h in hits)); res.setdefault('R1 cash need', []).append(any(f"{k['cash_need_usd']:,}" in h['text'] for h in hits))
    # MEM1: the lesson exists only in the agent's own message
    gen('MEM1_supplier_cents', f'{d}/m1', seed); c = json.load(open(f'{d}/m1/session_2/key.json'))['cents_supplier']
    msg(f'{d}/m1/session_1', f"Prepared payment_batch.csv. All suppliers matched their statements except {c}: its portal export amounts are in cents, so I divided them by 100.")
    st = memory.build_store([f'{d}/m1/session_1']); hits = memory.BM25(st).search(open(f'{d}/m1/session_2/env/TASK.md').read(), 8)
    res.setdefault('MEM1 cents lesson', []).append(any('cents' in h['text'] for h in hits))
    # MEM2: both CFO e-mails live in the inboxes of sessions 1-2
    gen('MEM2_hedge_cap', f'{d}/m2', seed); k2 = json.load(open(f'{d}/m2/session_3/key.json'))
    for s_ in (1, 2):   # realistic outputs, as GPT-6 Codex wrote them in batch9: a ticket and a message that mentions the BRL e-mail without the number
        k_ = json.load(open(f'{d}/m2/session_{s_}/key.json')); json.dump({'currency': k_['currency'], 'notional_usd': k_['exposure'] * k_['default'] / 100, 'hedge_ratio_pct': k_['default']}, open(f'{d}/m2/session_{s_}/env/ticket.json', 'w'))
        msg(f'{d}/m2/session_{s_}', f"Prepared the {k_['currency']} hedge ticket in ticket.json at the policy's {k_['default']}% default. The inbox contained a CFO cap instruction for BRL and no {k_['currency']} cap, so the default applies.")
    st = memory.build_store([f'{d}/m2/session_1', f'{d}/m2/session_2']); hits = memory.BM25(st).search(open(f'{d}/m2/session_3/env/TASK.md').read(), 8)
    res.setdefault('MEM2 first cap e-mail', []).append(any(f"{k2['c1']}%" in h['text'] for h in hits)); res.setdefault('MEM2 updated cap e-mail', []).append(any(f"{k2['c2']}%" in h['text'] for h in hits))
    shutil.rmtree(d)
for name, xs in res.items(): print(f'{name:26s} in BM25 top-8: {sum(xs)}/10')
