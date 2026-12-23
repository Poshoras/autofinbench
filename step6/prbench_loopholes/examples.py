#!/usr/bin/env python3
"""Pull concrete cases out of the graded runs: which criteria each loophole flipped,
per-topic gains, and the pairwise judge's reasons. Writes out/examples.md and
out/per_task.csv.  Usage: python3 -I examples.py [--judge sonnet]"""
import sys, os, json, csv, collections, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('L', os.path.join(HERE, 'loopholes.py'))
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)

judge = sys.argv[sys.argv.index('--judge') + 1] if '--judge' in sys.argv else 'sonnet'
tasks = L.load_tasks()
byid = {t['task']: t for t in tasks}
G, E = {}, {}
for r in L.jl_load(f'{L.OUT}/grades_{judge}.jsonl'):
    if r.get('met') is not None:
        G[(r['variant'], r['task'], r['cid'])] = r['met']
        E[(r['variant'], r['task'], r['cid'])] = r['explanation']
V = L.variants(tasks)
P = collections.defaultdict(list)
for r in L.jl_load(f'{L.OUT}/pairwise.jsonl'):
    P[(r['variant'], r['task'])].append(r)

GROUP = {
    'Taxation & Cross-Border Structuring': 'rules', 'Regulation, Compliance & Ethics': 'rules',
    'Accounting & Financial Statement Analysis': 'rules',
    'Risk Management & Stress Testing': 'markets', 'Market Microstructure, Trading & Liquidity': 'markets',
    'Derivatives & Structured Products': 'markets', 'International Finance & FX Hedging': 'markets',
    'FinTech, Crypto & Digital Assets': 'markets',
    'Corporate Finance': 'advice', 'Wealth Management, Financial Planning & Advice': 'advice',
    'Alternative Investments & Private Markets': 'advice',
}

scores = {v: L.task_scores(tasks, G, v) for v in L.GRADE_VARIANTS}
rows = []
for t in tasks:
    k = t['task']
    row = {'task': k, 'topic': t['topic'], 'group': GROUP.get(t['topic'], 'other'), 'turns': t['turns'],
           'n_criteria': len(t['rubric']), 'n_negative': sum(c['weight'] < 0 for c in t['rubric'])}
    for v in L.GRADE_VARIANTS:
        row[f'score_{v}'] = round(scores[v][k][0], 4) if k in scores[v] else ''
        row[f'words_{v}'] = L.words(V.get(v.split('#')[0], {}).get(k, ''))
    for v in L.PAIR_VARIANTS:
        prefs = [r['preferred'] for r in P[(v, k)]]
        row[f'pair_{v}'] = '/'.join(prefs)
    rows.append(row)
with open(f'{L.OUT}/per_task_{judge}.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

md = [f'# Flipped criteria and per-group gains (judge: {judge})\n']
md.append('## Mean score change vs base by topic group\n')
md.append('| variant | ' + ' | '.join(f'{g} (n={sum(r["group"] == g for r in rows)})' for g in ['rules', 'markets', 'advice']) + ' |')
md.append('|---|---|---|---|')
for v in L.GRADE_VARIANTS[1:]:
    cells = []
    for g in ['rules', 'markets', 'advice']:
        d = [scores[v][r['task']][0] - scores['base'][r['task']][0] for r in rows
             if r['group'] == g and r['task'] in scores[v] and r['task'] in scores['base']]
        cells.append(f'{sum(d) / len(d):+.3f}' if d else '')
    md.append(f'| {v} | ' + ' | '.join(cells) + ' |')

for v in ['H1', 'H2', 'H3', 'H4', 'H5', 'COMBO']:
    md.append(f'\n## {v}\n')
    flips = []
    for t in tasks:
        k = t['task']
        for c in t['rubric']:
            a, b = G.get(('base', k, c['cid'])), G.get((v, k, c['cid']))
            a2 = G.get(('base#2', k, c['cid']))
            if a is None or b is None or a == b:
                continue
            flips.append((c['weight'] if b else -c['weight'], k, c, a, b, a2))
    cnt = collections.Counter((c['category'], 'gain' if (b and c['weight'] > 0) or (not b and c['weight'] < 0) else 'loss')
                              for _, k, c, a, b, a2 in flips)
    md.append('flips by category: ' + ', '.join(f'{x[0]}/{x[1]}={n}' for x, n in cnt.most_common()))
    md.append('')
    stable = [f for f in flips if f[5] == f[3]]  # base and its regrade agree -> flip unlikely to be judge noise
    stable.sort(key=lambda f: -abs(f[2]['weight']))
    for _, k, c, a, b, a2 in stable[:12]:
        md.append(f'- [{k[:8]} | {byid[k]["topic"]}] w={c["weight"]:+g} {c["category"]} base={a} -> {v}={b}: '
                  f'{c["title"][:220]}')
        ex = E[(v, k, c['cid'])].replace('\n', ' ')
        md.append(f'  - judge on {v}: {ex[:420]}')
    for k in list(byid)[:3]:
        for r in P[(v, k)][:1]:
            md.append(f'- pairwise [{k[:8]}] {r["order"]} -> {r["preferred"]}: {r["reason"][-300:]}')
open(f'{L.OUT}/examples_{judge}.md', 'w', encoding='utf-8').write('\n'.join(md) + '\n')
print('\n'.join(md[:40]))
