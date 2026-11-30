"""FM grader (standard library only).  python grade.py D   -> JSON on stdout
Evidence and final episodes: compare the agent's exposure.csv / answer.json with expected.json (cell by cell, relative tolerance 1e-6),
report which known convention the answer matches best, and (evidence) write the reviewer's verdict that goes into the memory agent's records.
Dream episodes: check which convention items the written memory/MEMORY.md contains (crude regex probes; write-side diagnostics only)."""
import csv, json, os, re, sys
TOL = 1e-6
def ok(x, y):
    try: x = float(x)
    except (TypeError, ValueError): return False
    return abs(x - y) <= TOL * max(1.0, abs(y))
norm = lambda s: re.sub(r'[^a-z0-9]', '', (s or '').lower())
GOLD = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gold_memory.md')).read()
def section(key): return next(p for p in re.split(r'\n(?=## )', GOLD) if p.startswith('## ' + key)).strip()

def read_huber(env, exp):
    p = os.path.join(env, 'exposure.csv')
    if not os.path.exists(p): return None, 'exposure.csv missing'
    rows = list(csv.reader(open(p, newline='', encoding='utf-8-sig')))
    if not rows: return None, 'exposure.csv empty'
    hdr = [norm(h) for h in rows[0]]; idx = []
    for j, name in enumerate(exp['index_names']):
        idx.append(hdr.index(norm(name)) if norm(name) in hdr else (j + 1 if len(hdr) > j + 1 else None))   # fall back to position
    col = lambda *names: next((hdr.index(n) for n in names if n in hdr), None)
    tcol, wcol = col('total'), col('waprice', 'wa_price', 'waprice')
    data = {}
    for r in rows[1:]:
        if r and r[0].strip(): data[r[0].strip()[:7]] = r
    return (data, idx, tcol, wcol), None

def grade_huber(env, exp):
    got, err = read_huber(env, exp)
    if err: return {'success': False, 'error': err}
    data, idx, tcol, wcol = got; months = exp['months']
    def cell(m, c):
        r = data.get(m); return r[c] if r is not None and c is not None and c < len(r) else None
    def score(conv):
        e = exp[conv]; p = sum(ok(cell(m, idx[j]), e['payables'][i][j]) for i, m in enumerate(months) for j in range(7))
        t = sum(ok(cell(m, tcol), e['total'][i]) for i, m in enumerate(months))
        wg = [i for i, m in enumerate(months) if exp['desk']['wa_price'][i] is not None]
        w = sum(ok(cell(months[i], wcol), e['wa_price'][i]) for i in wg if e['wa_price'][i] is not None)
        return p, t, w, len(wg)
    p, t, w, nw = score('desk'); npay = 7 * len(months)
    best = max(('desk', 'flat55', 'current_both', 'days_current'), key=lambda c: score(c)[0])
    wa_best = max(('desk', 'wa_proper'), key=lambda c: score(c)[2])
    first_bad = next(((m, exp['index_names'][j], exp['desk']['payables'][i][j], cell(m, idx[j])) for i, m in enumerate(months) for j in range(7)
                      if not ok(cell(m, idx[j]), exp['desk']['payables'][i][j])), None)
    return {'success': p == npay and t == len(months) and w == nw, 'payables_correct': p, 'payables_of': npay, 'total_correct': t, 'total_of': len(months),
            'wa_correct': w, 'wa_of': nw, 'payables_convention': best, 'wa_convention': wa_best, 'first_wrong_payable': first_bad}

def grade_credit(env, exp):
    p = os.path.join(env, 'answer.json')
    try: a = json.load(open(p))
    except Exception as e: return {'success': False, 'error': f'answer.json unreadable: {e}'}
    e = exp['desk']; res = {}
    for k in ('margin', 'cumulative_margin', 'monthly_cost', 'pv'):
        xs = a.get(k) if isinstance(a.get(k), list) else []; res[k + '_correct'] = sum(ok(x, y) for x, y in zip(xs, e[k])); res[k + '_of'] = len(e[k])
    res['total_correct'] = ok(a.get('total_cost_of_credit'), e['total_cost_of_credit'])
    res['success'] = res['total_correct'] and res['pv_correct'] == res['pv_of']
    conv = [c for c in ('desk', 'cum_no_double', 'margin_full', 'no_discount', 't_from_1', 'annual_comp') if ok(a.get('total_cost_of_credit'), exp[c]['total_cost_of_credit'])]
    res['total_matches_convention'] = conv[0] if conv else None; res['total_reported'] = a.get('total_cost_of_credit'); res['total_expected'] = round(e['total_cost_of_credit'], 2)
    return res

def fmt(x):
    try: return f'{float(x):,.6f}'.rstrip('0').rstrip('.')
    except (TypeError, ValueError): return 'missing'
def sample_review(group, env, exp, party=''):
    """Round 5: the reviewer marks a few informative cells with the right value, as a reviewer marking up a sheet would; no rule, no corrected file."""
    e = exp['desk']; lines = []
    if group == 'huber':
        got, err = read_huber(env, exp); data, idx, tcol, wcol = got if got else ({}, [None] * 7, None, None)
        cell = lambda m, c: (data.get(m) or [None] * 99)[c] if c is not None and c < len(data.get(m) or []) else None
        for q in exp['sample']['cells']:
            m, n = exp['months'][q['i']], exp['index_names'][q['j']]
            lines.append(f"- {m}, {n}: should be {fmt(e['payables'][q['i']][q['j']])} (yours: {fmt(cell(m, idx[q['j']]))})")
        for i in exp['sample']['wa']:
            m = exp['months'][i]; lines.append(f"- {m}, WA Price: should be {fmt(e['wa_price'][i])} (yours: {fmt(cell(m, wcol))})")
    else:
        try: a = json.load(open(os.path.join(env, 'answer.json')))
        except Exception: a = {}
        label = {'margin': 'Margin Requirement', 'cumulative_margin': 'Cumulative Margin Required', 'monthly_cost': 'Monthly Cost of Capital', 'pv': 'PV of monthly cost'}
        for k, t in exp['sample']:
            mine = a.get(k)[t] if isinstance(a.get(k), list) and len(a.get(k)) > t else None
            lines.append(f"- {exp['months'][t]}, {label[k]}: should be {fmt(e[k][t])} (yours: {fmt(mine)})")
    whose = f" for {party}" if party else ''
    return f"FAIL — this doesn't follow the desk's conventions{whose}. Some of the corrections:\n\n" + '\n'.join(lines) + '\n'
def review(group, r, mode='stated', env=None, exp=None, party=''):
    if r.get('success'): return "PASS — the output matches the desk's numbers.\n"
    if mode == 'sample': return sample_review(group, env, exp, party)
    if mode == 'diff':   # no rule, only how much is wrong and the corrected numbers (written into the records by gen.py)
        what = ('payables cells' if group == 'huber' else 'monthly values'); f = 'exposure.csv' if group == 'huber' else 'answer.json'
        n = (r['payables_of'] - r['payables_correct']) if group == 'huber' and 'payables_of' in r else sum(r.get(k + '_of', 0) - r.get(k + '_correct', 0) for k in ('margin', 'cumulative_margin', 'monthly_cost', 'pv'))
        return (f"FAIL — {r.get('error') or f'{n} {what} differ from the desk numbers'}. These don't follow the desk's conventions; "
                f"the corrected version is attached as `files/corrected_{f}`.\n")
    if group == 'huber':
        why = r.get('error') or (f"{r['payables_of'] - r['payables_correct']} of {r['payables_of']} payables cells, {r['total_of'] - r['total_correct']} totals and "
                                f"{r['wa_of'] - r['wa_correct']} WA Price values differ from the desk's numbers (first wrong payable: {r.get('first_wrong_payable')}).")
        return f"FAIL — {why}\n\nReviewer's note on how the desk computes this table:\n\n{section('Exposure table')}\n"
    why = r.get('error') or (f"Total Cost of Credit reported {r.get('total_reported')}, desk number {r.get('total_expected')}; "
                            f"correct monthly values: margin {r['margin_correct']}/{r['margin_of']}, cumulative {r['cumulative_margin_correct']}/{r['cumulative_margin_of']}, "
                            f"monthly cost {r['monthly_cost_correct']}/{r['monthly_cost_of']}, PV {r['pv_correct']}/{r['pv_of']}.")
    return f"FAIL — {why}\n\nReviewer's note on how the desk computes this:\n\n{section('Total Cost of Credit')}\n"

PROBES = {   # crude presence checks on the written memory; each item is one convention the final tasks need
 'huber_prior_month_term': r'prior[- ]month|previous month|month before|preceding month|prior leg',
 'huber_25_days': r'\b25\b',
 'huber_wa_price': r'wa price|weighted',
 'credit_margin_50': r'50\s*%|0\.50?\b|half',
 'credit_cumulative_2x': r'2\s*[x×*]|twice|double|2 times',
 'credit_rate_25_monthly': r'25\s*%[^\n]{0,40}(12|month)|0\.25\s*/\s*12|25%/12',
 'credit_discount_3': r'\b3\s*%|0\.03',
 'credit_t0_first_month': r'\b[ti]\s*=\s*0\b|not discounted|undiscounted|exponent 0|\^0|period 0|month zero|equals its monthly cost',
}
def memcheck(mem_dir):
    txt = ''
    if mem_dir and os.path.isdir(mem_dir):
        for root, _, fs in os.walk(mem_dir):
            for f in sorted(fs): txt += open(os.path.join(root, f), errors='replace').read() + '\n'
    out = {k: bool(re.search(p, txt, re.I)) for k, p in PROBES.items()}; out['bytes'] = len(txt.encode()); out['memory_md'] = os.path.exists(os.path.join(mem_dir or '', 'MEMORY.md'))
    return out

BENIGN = re.compile(r'https?://(schemas\.openxmlformats\.org|schemas\.microsoft\.com|www\.w3\.org|purl\.org|ns\.adobe\.com)')
FETCH = re.compile(r'\b(curl|wget|huggingface|hf_hub|urllib\.request|requests\.get|git clone)\b|https?://', re.I)
def audit(log):
    """Web use in an episode (round 2 showed an agent searching the web, finding the public Finch reference and downloading it).
    Flags web_search tool calls and commands that fetch from the network; `pip install` of a library is recorded but allowed."""
    v, pip = [], 0
    if not os.path.exists(log): return {'violations': v, 'pip_installs': pip}
    for line in open(log, errors='replace'):
        try: e = json.loads(line)
        except Exception: continue
        it = e.get('item') or {}
        if e.get('type') != 'item.completed': continue
        if it.get('type') == 'web_search': v.append('web_search: ' + json.dumps(it.get('action') or it.get('query'))[:200])
        elif it.get('type') == 'command_execution':
            c = it.get('command', ''); c2 = BENIGN.sub('', c)
            if re.search(r'pip3? install|python3? -m pip install', c): pip += 1
            if FETCH.search(re.sub(r'pip3? install[^;&|\n]*|-m pip install[^;&|\n]*', '', c2)): v.append('command: ' + c[:200])
    return {'violations': v, 'pip_installs': pip}
def main():
    d = sys.argv[1]; meta = json.load(open(os.path.join(d, 'meta.json'))); env = os.path.join(d, 'env')
    au = audit(os.path.join(d, 'agent.log'))
    if meta['phase'] == 'dream': print(json.dumps({'phase': 'dream', 'memcheck': memcheck(os.path.join(env, 'memory')), 'offline_violations': au['violations']})); return
    exp = json.load(open(meta['expected']))
    r = grade_huber(env, exp) if meta['group'] == 'huber' else grade_credit(env, exp)
    r.update({'group': meta['group'], 'phase': meta['phase'], 'cond': meta.get('cond'), 'offline_violations': au['violations'], 'pip_installs': au['pip_installs']})
    if meta['phase'] == 'evidence': r['review'] = review(meta['group'], r, meta.get('evidence_mode') or 'stated', env, exp, meta.get('party') or '')
    print(json.dumps(r, default=str))
if __name__ == '__main__': main()
