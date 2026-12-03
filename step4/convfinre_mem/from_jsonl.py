"""Convert a Conv-FinRe-format jsonl (one row per user and step, cumulative `messages`, task message last) into run.py's
format. Round j = what step j+1 adds to step j's input (round 0 = step 1's input), so any inserted noise lands in the
round whose step first shows it. `noise: true` is kept only as a provenance tag; run.py shows role + content only.
`prompt` is not used. Checks: steps are prefix-consistent and the last message of each step is the task.
    python from_jsonl.py ../conv_noise4x.jsonl data/cfm_user0_codexnoise.json --users User_0
"""
import argparse, json, collections
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('--users', default='')
a = ap.parse_args(); keep = set(filter(None, a.users.split(',')))
by = collections.defaultdict(dict)
for l in open(a.src):
    r = json.loads(l)
    if not keep or r['user_id'] in keep: by[r['user_id']][r['step']] = r
out = {}
for uid, S in by.items():
    ks = sorted(S); assert ks == list(range(1, len(ks) + 1)), (uid, ks)
    inp = {k: S[k]['messages'][:-1] for k in ks}
    for k in ks[1:]: assert inp[k][:len(inp[k - 1])] == inp[k - 1], ('not prefix-consistent', uid, k)
    rounds = [inp[1]] + [inp[k][len(inp[k - 1]):] for k in ks[1:]]
    steps = [{'step': k, 'date': S[k]['date'], 'task': S[k]['messages'][-1]['content'], 'labels': S[k]['labels']} for k in ks]
    assert 'You are a personalized investment advisor' in steps[0]['task']
    out[uid] = {'rounds': rounds, 'steps': steps}
    nz = sum(len(m['content']) for r in rounds for m in r if m.get('noise')); tot = sum(len(m['content']) for r in rounds for m in r)
    print(f'{uid}: {len(steps)} steps, {len(rounds)} rounds, {tot} chars, noise {nz} ({nz / max(1, tot - nz):.2f}x original)')
json.dump({'version': 1, 'source': a.src, 'users': out}, open(a.dst, 'w'), ensure_ascii=False)
