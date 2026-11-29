"""Token-of-pass on step3 q001-q025 (inline setting, no tools) for the 3-model set, from real codex usage logs.
token-of-pass_m = (total tokens over all items) / (number of items fully passed)   [Cost-of-Pass, Erol et al. 2025, with tokens instead of dollars]
Prices are NOT assumed: cost-of-pass_m = p_in_m*U + p_cache_m*C + p_out_m*O  per pass, with U/C/O reported below.
Assumption: output_tokens already includes reasoning_output_tokens (reported separately as a breakdown)."""
import csv, json, os, statistics as st, collections
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'step3')
use = list(csv.DictReader(open('usage.csv'))); mat = {r['qid']: r for r in json.load(open(f'{R}/results_model_matrix.json'))}
rel = {r['qid']: r for r in json.load(open(f'{R}/results_reliability.json'))}
models = ['gpt-6-astra', 'gpt-6-luna', 'gpt-5.6-luna']; out = []
def passed(q, m, k): return (rel[q]['scores'][k - 1] if m == 'gpt-6-astra' else mat[q][m]) == 1.0
out.append('| model | items passed (strict) | uncached input / item | cached input / item | output / item (of which reasoning) | **tokens per pass** (uncached / cached / output) |')
out.append('|---|---|---|---|---|---|')
tp = {}
for m in models:
    rows = [r for r in use if r['model'] == m and r['k'] == '1' and r['qid'] in mat]
    U = sum(int(r['input_tokens']) - int(r['cached_input_tokens']) for r in rows); C = sum(int(r['cached_input_tokens']) for r in rows)
    O = sum(int(r['output_tokens']) for r in rows); RE = sum(int(r['reasoning_output_tokens']) for r in rows); n = len(rows)
    P = sum(passed(r['qid'], m, 1) for r in rows); tp[m] = (U / P, C / P, O / P)
    out.append(f'| {m} | {P}/{n} | {U/n:,.0f} | {C/n:,.0f} | {O/n:,.0f} ({RE/n:,.0f}) | {U/P:,.0f} / {C/P:,.0f} / {O/P:,.0f} |')
out.append('')
a = tp['gpt-6-astra']
for m in models[1:]:
    b = tp[m]
    out.append(f'- {m} vs gpt-6-astra, output tokens per pass: {b[2]/a[2]:.2f}×; uncached input per pass: {b[0]/a[0]:.2f}×. '
               f'So {m} is cheaper per correct item only if its per-token prices are below roughly these ratios of gpt-6-astra\'s (exact break-even depends on the price mix).')
# caching variance on identical prompts (gpt-6-astra k=1..3)
cv = []
for q in sorted(mat):
    rs = [r for r in use if r['model'] == 'gpt-6-astra' and r['qid'] == q]
    if len(rs) == 3:
        unc = [int(r['input_tokens']) - int(r['cached_input_tokens']) for r in rs]; cv.append((q, min(unc), max(unc), int(rs[0]['input_tokens'])))
spread = [(mx - mn) / tot for q, mn, mx, tot in cv if tot]
out.append('')
out.append(f'- Same prompt, three runs (gpt-6-astra, 25 items): the uncached share of input varies by a median of {st.median(spread)*100:.0f}% of the prompt (max {max(spread)*100:.0f}%), purely from cache hits. '
           'Token counts alone therefore do not determine billed cost (cf. "Token Reduction Is Not Cost Reduction").')
# per family for gpt-6-luna vs astra
fam = collections.defaultdict(lambda: {m: [0, 0] for m in models})
for r in use:
    if r['k'] != '1' or r['qid'] not in mat: continue
    f = mat[r['qid']]['family']; fam[f][r['model']][0] += int(r['output_tokens']); fam[f][r['model']][1] += passed(r['qid'], r['model'], 1)
out.append('')
out.append('| family | output tokens per pass: astra / 6-luna / 5.6-luna |'); out.append('|---|---|')
for f in sorted(fam):
    cells = [(f"{fam[f][m][0]/fam[f][m][1]:,.0f}" if fam[f][m][1] else '∞ (0 passes)') for m in models]
    out.append(f'| {f} | ' + ' / '.join(cells) + ' |')
open('results.md', 'w').write('# A1 · token-of-pass on step3 (real usage logs)\n\n' + __doc__.strip() + '\n\n' + '\n'.join(out) + '\n'); print('\n'.join(out))
