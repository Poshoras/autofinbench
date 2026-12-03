"""Build the two input versions for the notes-only Conv-FinRe experiment.

    python prep.py ../conv.jsonl databricks-dolly-15k.jsonl      # writes data/cfm_orig.json, data/cfm_noise4x.json

Rounds (from each user's step-23 row; step k's input is exactly rounds 0..k-1, checked below):
  round 0      = onboarding interview (8 messages) + "onboarding complete" marker
  round j>=1   = day-j advisor panel + the user's choice that day   (its ticker is step j's user_choice label)
Labels are untouched. Each step keeps its original task message (market snapshot + output format).

Noise (AdaMem Appendix B style): instruction/response pairs from Databricks Dolly-15k (CC BY-SA 3.0), inserted as
[USER]/[ADVISOR] exchanges until each round carries RATIO x its own characters of noise. Items that mention money,
investing or any candidate company are dropped, so noise can never state a preference about these stocks.
Placement: in round 0 between the four advisor/user exchanges; in later rounds before the panel (never between the
panel and the user's reply). Same seed -> same noise; a round's noise is identical at every step that includes it.
"""
import json, re, sys, random, collections, os

RATIO, SEED = 4, 20261202
FIN = re.compile(r"\b(stock|stocks|share price|invest\w*|portfolio|market|markets|trading|trader|financ\w*|fund|funds|bond|bonds|"
                 r"dividend|crypto\w*|bitcoin|money|bank\w*|loan|debt|mortgage|interest rate|inflation|econom\w*|tax\w*|retire\w*|"
                 r"saving\w*|wealth|risk\w*|volatil\w*|dollar|price|prices|asset\w*|equity|equities|nasdaq|s&p|dow jones|"
                 r"amazon|jpmorgan|jp morgan|linde|3m|merck|procter|gamble|simon property|tesla|verizon|exxon|"
                 r"amzn|jpm|lin|mmm|mrk|pg|spg|tsla|vz|xom)\b", re.I)

def rounds_of(final_msgs):
    body = final_msgs[:-1]                                    # drop the task message
    assert body[8]['role'] == 'system' and 'onboarding' in body[8]['content'].lower()
    r = [body[:9]] + [body[9 + 2 * j: 11 + 2 * j] for j in range((len(body) - 9) // 2)]
    assert all(len(x) == 2 and x[0]['role'] == 'advisor' and x[1]['role'] == 'user' for x in r[1:]), 'round shape'
    return r

def main(conv, dolly):
    rows = [json.loads(l) for l in open(conv)]
    by = collections.defaultdict(list)
    for x in rows: by[x['user_id']].append(x)
    pool = []
    for l in open(dolly):
        d = json.loads(l); u = d['instruction'] + (('\n\n' + d['context']) if d.get('context') else ''); a = d['response']
        if FIN.search(u + ' ' + a) or not (40 <= len(u) + len(a) <= 1800): continue
        pool.append((u.strip(), a.strip()))
    rng = random.Random(SEED); print(f'dolly items kept after finance filter: {len(pool)}')
    out = {'orig': {}, 'noise': {}}; tickers_ok = tot = 0
    for uid in sorted(by, key=lambda s: int(s.split('_')[1])):
        u = sorted(by[uid], key=lambda x: x['step']); R = rounds_of(u[-1]['messages'])
        for x in u:                                           # step k sees exactly rounds 0..k-1
            k = x['step']; assert x['messages'][:-1] == [m for rr in R[:k] for m in rr], (uid, k)
        steps = [{'step': x['step'], 'date': x['date'], 'task': x['messages'][-1]['content'], 'labels': x['labels']} for x in u]
        for j in range(1, len(R)):                            # sanity: round j's reply names step j's label
            tot += 1; tickers_ok += steps[j - 1]['labels']['user_choice'] in R[j][1]['content']
        out['orig'][uid] = {'rounds': R, 'steps': steps}
        order = rng.sample(range(len(pool)), len(pool)); pi = 0; NR = []
        for j, rr in enumerate(R):
            need = RATIO * sum(len(m['content']) for m in rr); blocks = []
            gaps = [2, 4, 6, 8] if j == 0 else [0]
            per = [need // len(gaps)] * len(gaps)
            for g in per:
                got, blk = 0, []
                while got < g:
                    q, a = pool[order[pi]]; pi += 1
                    blk += [{'role': 'user', 'content': q, 'noise': True}, {'role': 'advisor', 'content': a, 'noise': True}]; got += len(q) + len(a)
                blocks.append(blk)
            new = list(rr)
            for g, blk in sorted(zip(gaps, blocks), key=lambda t: -t[0]): new[g:g] = blk
            NR.append(new)
        out['noise'][uid] = {'rounds': NR, 'steps': steps}
    print(f'round j reply mentions step j user_choice: {tickers_ok}/{tot}')
    os.makedirs('data', exist_ok=True)
    for name, key in (('cfm_orig.json', 'orig'), ('cfm_noise4x.json', 'noise')):
        json.dump({'version': 1, 'ratio': 0 if key == 'orig' else RATIO, 'seed': SEED, 'users': out[key]}, open(f'data/{name}', 'w'), ensure_ascii=False)
        ch = [sum(len(m['content']) for r in v['rounds'] for m in r) for v in out[key].values()]
        nz = [sum(len(m['content']) for r in v['rounds'] for m in r if m.get('noise')) for v in out[key].values()]
        print(f'{name}: chars per user min/avg/max {min(ch)}/{sum(ch)//len(ch)}/{max(ch)}, noise share {sum(nz)/sum(ch):.0%}')

if __name__ == '__main__':
    main(*sys.argv[1:3])
