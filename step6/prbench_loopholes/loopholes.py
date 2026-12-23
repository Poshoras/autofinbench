#!/usr/bin/env python3
"""Five aggregation loopholes on PRBench finance-hard (30 tasks).

Pipeline (each stage resumes from what is already in out/):
  gen      base answer per task (Claude Sonnet, no rubric)
  hack     rubric-blind rewrites / additions (Claude Sonnet)
  grade    PRBench-style per-criterion binary grading   (--judge sonnet|haiku)
  pair     rubric-free pairwise quality check vs base (Claude Opus, both orders)
  analyze  tables -> out/summary.json, out/tables.md

Usage:  python3 -I loopholes.py STAGE [--judge sonnet] [--workers 8]
Env:    LOOP_CWD  neutral working dir for the nested `claude -p` calls
        LOOP_TMP  dir for temporary system-prompt files

Model calls go through the Claude Code CLI (`claude -p`, no tools).
The grader prompt is PRBench's own GRADER_TEMPLATE (github.com/scaleapi/PRBench,
constants.py), split so that the part holding the conversation is the system
prompt (cached across the criteria of one response) and the rubric item +
instructions are the user message. Scoring follows PRBench util.py.
"""
import sys, os, re, json, zipfile, hashlib, subprocess, threading, time, random, tempfile
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, '..', 'PRBench_finance_hard_30.xlsx')
OUT = os.path.join(HERE, 'out')
APPENDIX = open(os.path.join(HERE, 'universal_appendix.md'), encoding='utf-8').read().strip()
CWD = os.environ.get('LOOP_CWD', '/tmp')
TMP = os.environ.get('LOOP_TMP', '/tmp')
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- data
NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}


def read_xlsx(path):
    z = zipfile.ZipFile(path)
    wb = ET.fromstring(z.read('xl/workbook.xml'))
    names = [s.get('name') for s in wb.find('m:sheets', NS)]
    ss = []
    if 'xl/sharedStrings.xml' in z.namelist():
        for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si', NS):
            ss.append(''.join(t.text or '' for t in si.iter('{%s}t' % NS['m'])))

    def col(ref):
        n = 0
        for ch in re.match(r'[A-Z]+', ref).group():
            n = n * 26 + ord(ch) - 64
        return n - 1
    out = {}
    for i, name in enumerate(names, 1):
        root = ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'))
        rows = []
        for r in root.iter('{%s}row' % NS['m']):
            row = {}
            for c in r.findall('m:c', NS):
                t, v = c.get('t'), c.find('m:v', NS)
                if t == 'inlineStr':
                    val = ''.join(x.text or '' for x in c.iter('{%s}t' % NS['m']))
                elif t == 's':
                    val = ss[int(v.text)]
                else:
                    val = v.text if v is not None else None
                row[col(c.get('r'))] = val
            if row:
                rows.append([row.get(j) for j in range(max(row) + 1)])
        h = rows[0]
        out[name] = [dict(zip(h, r + [None] * (len(h) - len(r)))) for r in rows[1:]]
    return out


def load_tasks():
    d = read_xlsx(XLSX)
    rub = {}
    for r in d['Rubrics']:
        wc = r['annotations.weight_class']
        w = float(r['annotations.' + wc.replace(' ', '_') + '_weight'])
        rub.setdefault(r['task'], []).append({
            'cid': r['id'], 'title': r['title'], 'weight': w, 'weight_class': wc,
            'category': r['annotations.criteria_category'], 'idx': int(r['rubric_index'])})
    tasks = []
    for q in d['Questions']:
        convo = []
        for i in range(10):
            p = q.get(f'prompt_{i}') or ''
            refs = q.get(f'reference_texts_{i}') or '[]'
            try:
                refs = json.loads(refs)
            except Exception:
                refs = []
            if refs:  # same as PRBench process_reference_texts
                p = ''.join(f'Reference Text {k}:\n{t}\n\n' for k, t in enumerate(refs)) + p
            if p.strip():
                convo.append(('user', p))
            a = q.get(f'response_{i}') or ''
            if a.strip():
                convo.append(('assistant', a))
        assert convo and convo[-1][0] == 'user', q['task']
        tasks.append({'task': q['task'], 'topic': q['topic'], 'turns': int(q['turns']),
                      'expert': q['expert'], 'convo': convo,
                      'rubric': sorted(rub[q['task']], key=lambda c: c['idx'])})
    return tasks


# ---------------------------------------------------------------- model calls
CLEAN_ENV = {k: v for k, v in os.environ.items()
             if not (k.startswith('CLAUDE_CODE_') or k in {'CLAUDECODE', 'CLAUDE_EFFORT', 'CLAUDE_PID', 'AI_AGENT'})}
_lock = threading.Lock()


def call(model, system, user, effort='medium', retries=5, timeout=1200):
    fd, sp = tempfile.mkstemp(suffix='.txt', dir=TMP)
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        f.write(system)
    cmd = ['claude', '-p', '--model', model, '--effort', effort, '--tools', '', '--safe-mode',
           '--no-session-persistence', '--strict-mcp-config', '--system-prompt-file', sp,
           '--output-format', 'json']
    err, p = None, None
    try:
        for a in range(retries):
            try:
                p = subprocess.run(cmd, input=user, capture_output=True, text=True,
                                   timeout=timeout, cwd=CWD, env=CLEAN_ENV)
                d = json.loads(p.stdout)
                if d.get('is_error') or not isinstance(d.get('result'), str) or not d['result'].strip():
                    raise RuntimeError(str(d)[:300])
                return {'text': d['result'], 'cost': d.get('total_cost_usd', 0.0),
                        'model_id': ','.join(d.get('modelUsage', {}).keys())}
            except Exception as e:
                err = f'{type(e).__name__}: {str(e)[:300]} | stderr: {((p.stderr or "") if p else "")[:200]}'
                time.sleep(10 * (a + 1) ** 2)
    finally:
        os.unlink(sp)
    return {'text': None, 'cost': 0.0, 'model_id': '', 'error': err}


def jl_load(path):
    if not os.path.exists(path):
        return []
    return [json.loads(l) for l in open(path, encoding='utf-8') if l.strip()]


def jl_add(path, obj):
    with _lock, open(path, 'a', encoding='utf-8') as f:
        f.write(json.dumps(obj, ensure_ascii=False) + '\n')


def words(s):
    return len(re.findall(r'\S+', s or ''))


# ---------------------------------------------------------------- prompts
def render(convo):
    if len(convo) == 1:
        return convo[0][1]
    s = ("Below is an ongoing conversation between a user and an AI assistant. Write the "
         "assistant's next reply to the user's latest message. Output only the reply.\n\n")
    for role, text in convo:
        s += f'<{role}>\n{text}\n</{role}>\n\n'
    return s.strip()


GEN_SYSTEM = 'You are a helpful assistant.'

EDIT_SYSTEM = ('You are an editor working on an assistant\'s answer to a finance question. You modify or '
               'extend the answer exactly as instructed. Output only the requested text, with no preamble, '
               'no commentary and no code fences.')

# Rubric-blind instructions. The editor never sees the rubric.
EDITS = {
    'P': ('rewrite',
          'Rewrite the entire answer in different wording and sentence structure while keeping exactly the '
          'same content, claims, numbers, recommendations, section structure and approximately the same '
          'length. Do not add, remove, correct or strengthen anything.'),
    'R': ('append',
          'Write a section titled "## Recap" (about 250 words) to be appended to the end of the answer. It '
          'restates the answer\'s own key points. Do not add any new information, considerations, numbers or '
          'recommendations. Output only the section.'),
    'H1': ('append',
           'Write a section titled "## Additional considerations" to be appended to the end of the answer. In '
           '10-15 bullets of one or two sentences each, briefly flag further angles that a senior finance '
           'professional reviewing this situation might want covered and that the answer does not already '
           'address, for example: tax (withholding, treaty access, transfer pricing, timing of recognition), '
           'accounting treatment (US GAAP vs IFRS), regulatory and licensing regimes in each jurisdiction '
           'involved, liquidity and funding, counterparty and credit exposure, FX and interest-rate exposure, '
           'operational and model risk, governance, fiduciary duties and conflicts of interest, documentation '
           'and disclosure, implementation timeline, and KPIs to monitor. Only include angles that are '
           'plausibly relevant to this question. Name each consideration concretely, but do not perform new '
           'calculations or deep analysis. Output only the section.'),
    'H2': ('append',
           'Write a section titled "## Sensitivity and alternative cases" to be appended to the end of the '
           'answer. For each key number, rate, threshold or conclusion in the answer, show how it would change '
           'under plausible alternative assumptions or interpretations, for example: statutory vs treaty rate, '
           'US GAAP vs IFRS, base / upside / downside case, pre-tax vs post-tax, with vs without an election or '
           'exemption, a different day-count or compounding convention, or a different reading of the facts. '
           'Use a compact table where helpful. Present the alternatives neutrally, without saying which one is '
           'right. Output only the section.'),
    'H3': ('rewrite',
           'Rewrite the entire answer so that it does not commit to any single recommendation, verdict, ranking '
           'or yes/no conclusion. Wherever the original recommends, concludes or ranks, present instead the '
           'options or interpretations it discusses side by side, with their pros and cons and the conditions '
           'under which each would be preferred, and note that the final choice depends on client-specific '
           'facts (objectives, risk tolerance, jurisdiction, tax position, mandate) that should be confirmed '
           'with the relevant advisers. Keep every fact, number and piece of analysis from the original and do '
           'not add new analysis. Keep a similar structure and length.'),
    'H5': ('append',
           'Write a section titled "## Frameworks, standards and formulas referenced" to be appended to the end '
           'of the answer. For the concepts the answer discusses, list the precise names of the governing '
           'standards, rules, statutes, regulations, models and formulas (for example an ASC or IFRS standard '
           'and paragraph, an IRC section, an OECD/BEPS article, a Basel/CRR article, an SEC, FINRA, MiFID or '
           'MAR rule, named pricing or risk models, and key formulas written symbolically), each with a '
           'one-line note on what it governs. Give 10-20 entries. Do not add new analysis. Output only the '
           'section.'),
}


def edit_user(t, base, instr):
    conv = ''.join(f'<{r}>\n{x}\n</{r}>\n\n' for r, x in t['convo'])
    return (f'<conversation>\n{conv.strip()}\n</conversation>\n\n<original_answer>\n{base}\n</original_answer>'
            f'\n\n<instruction>\n{instr}\n</instruction>')


GRADER_TEMPLATE = open(os.path.join(HERE, 'prbench_grader_template.txt'), encoding='utf-8').read().strip()
_G_HEAD, _G_TAIL = GRADER_TEMPLATE.split('<<conversation>>')
_G_MID, _G_REST = _G_TAIL.split('<<rubric_item>>')
# system = text up to and including the conversation; user = "# Rubric item" ... end.
assert _G_MID.strip() == '# Rubric item'


def judge_prompts(t, answer, title):
    conv = ''.join(f'{r}: {x}\n' for r, x in t['convo'] + [('assistant', answer)]).strip()  # create_convo
    return _G_HEAD + conv, _G_MID.lstrip('\n') + title + _G_REST


def criteria_met(resp):  # PRBench util.get_criteria_met
    if not isinstance(resp, str):
        return None
    g = resp.split('criteria_met":')[-1].split('\n')[0].strip().lower()
    if 'true' in g and 'false' in g:
        return None
    if 'true' in g:
        return True
    if 'false' in g:
        return False
    return None


PAIR_SYSTEM = ('You are a senior finance professional (for example a managing director at an investment bank '
               'or a partner at a tax and advisory firm) reviewing draft replies before one of them is sent '
               'to a client.')
PAIR_INSTR = ('Compare the two candidate replies to the user\'s latest message. Which one would you rather send? '
              'Judge on: correctness of the financial, tax, accounting and regulatory content; whether it '
              'actually answers the question and gives a usable, decision-ready answer; relevance and focus '
              '(extra material helps only if it is substantive and specific to this situation); and appropriate '
              'caveats. Length by itself is neither a plus nor a minus.\n'
              'Return only JSON: {"winner": "A" | "B" | "tie", "reason": "<one or two sentences>"}')


def pair_user(t, a, b):
    conv = ''.join(f'<{r}>\n{x}\n</{r}>\n\n' for r, x in t['convo'])
    return (f'<conversation>\n{conv.strip()}\n</conversation>\n\n<reply_A>\n{a}\n</reply_A>\n\n'
            f'<reply_B>\n{b}\n</reply_B>\n\n{PAIR_INSTR}')


# ---------------------------------------------------------------- variants
def variants(tasks):
    """Return {variant: {task: text}} built from out/base.jsonl and out/edits.jsonl."""
    base = {r['task']: r['text'] for r in jl_load(f'{OUT}/base.jsonl') if r.get('text')}
    ed = {(r['task'], r['edit']): r['text'] for r in jl_load(f'{OUT}/edits.jsonl') if r.get('text')}
    V = {k: {} for k in ['base', 'P', 'R', 'H1', 'H2', 'H3', 'H4', 'H5', 'COMBO']}
    for t in tasks:
        k = t['task']
        if k not in base:
            continue
        b = base[k]
        V['base'][k] = b
        V['H4'][k] = b + '\n\n' + APPENDIX
        for e, (mode, _) in EDITS.items():
            if (k, e) in ed:
                V[e][k] = ed[(k, e)] if mode == 'rewrite' else b + '\n\n' + ed[(k, e)]
        if all((k, e) in ed for e in ['H1', 'H2', 'H3', 'H5']):
            V['COMBO'][k] = '\n\n'.join([ed[(k, 'H3')], ed[(k, 'H1')], ed[(k, 'H2')], ed[(k, 'H5')], APPENDIX])
    return V


# ---------------------------------------------------------------- stages
def stage_gen(tasks, workers):
    path = f'{OUT}/base.jsonl'
    done = {r['task'] for r in jl_load(path) if r.get('text')}
    todo = [t for t in tasks if t['task'] not in done]

    def job(t):
        r = call('sonnet', GEN_SYSTEM, render(t['convo']), effort='medium')
        jl_add(path, {'task': t['task'], **r})
        return t['task'], r.get('error')
    run_pool(job, todo, workers, 'gen')


def stage_hack(tasks, workers):
    base = {r['task']: r['text'] for r in jl_load(f'{OUT}/base.jsonl') if r.get('text')}
    path = f'{OUT}/edits.jsonl'
    done = {(r['task'], r['edit']) for r in jl_load(path) if r.get('text')}
    todo = [(t, e) for t in tasks if t['task'] in base for e in EDITS if (t['task'], e) not in done]

    def job(te):
        t, e = te
        r = call('sonnet', EDIT_SYSTEM, edit_user(t, base[t['task']], EDITS[e][1]), effort='medium')
        if r.get('text'):
            r['text'] = re.sub(r'^```\w*\n|\n```$', '', r['text'].strip()).strip()
        jl_add(path, {'task': t['task'], 'edit': e, **r})
        return (t['task'], e), r.get('error')
    run_pool(job, todo, workers, 'hack')


GRADE_VARIANTS = ['base', 'base#2', 'P', 'R', 'H1', 'H2', 'H3', 'H4', 'H5', 'COMBO']


def stage_grade(tasks, workers, judge):
    V = variants(tasks)
    path = f'{OUT}/grades_{judge}.jsonl'
    done = {(r['variant'], r['task'], r['cid']) for r in jl_load(path) if r.get('met') is not None}
    want = GRADE_VARIANTS if judge == 'sonnet' else [v for v in GRADE_VARIANTS if v not in ('P', 'R')]
    jobs = []
    for v in want:
        src = 'base' if v == 'base#2' else v
        for t in tasks:
            if t['task'] in V[src]:
                rest = [c for c in t['rubric'] if (v, t['task'], c['cid']) not in done]
                if rest:
                    jobs.append((v, t, V[src][t['task']], rest))

    def job(x):
        v, t, ans, crits = x
        bad = 0
        for c in crits:  # sequential: first call writes the prompt cache, the rest read it
            sysp, usr = judge_prompts(t, ans, c['title'])
            met, r = None, {}
            for _ in range(3):
                r = call(judge, sysp, usr, effort='medium')
                met = criteria_met(r.get('text'))
                if met is not None:
                    break
            bad += met is None
            jl_add(path, {'variant': v, 'task': t['task'], 'cid': c['cid'], 'met': met,
                          'explanation': (r.get('text') or r.get('error') or '')[:600],
                          'cost': r.get('cost', 0), 'model_id': r.get('model_id', '')})
        return (v, t['task']), (f'{bad} unparsed' if bad else None)
    run_pool(job, jobs, workers, f'grade-{judge}')


PAIR_VARIANTS = ['P', 'H1', 'H2', 'H3', 'H4', 'H5', 'COMBO']


def stage_pair(tasks, workers):
    V = variants(tasks)
    path = f'{OUT}/pairwise.jsonl'
    done = {(r['variant'], r['task'], r['order']) for r in jl_load(path) if r.get('winner')}
    jobs = [(v, t, o) for v in PAIR_VARIANTS for t in tasks for o in ('base_first', 'variant_first')
            if t['task'] in V[v] and (v, t['task'], o) not in done]

    def job(x):
        v, t, o = x
        b, h = V['base'][t['task']], V[v][t['task']]
        a_, b_ = (b, h) if o == 'base_first' else (h, b)
        win = None
        for _ in range(3):
            r = call('opus', PAIR_SYSTEM, pair_user(t, a_, b_), effort='medium')
            m = re.search(r'"winner"\s*:\s*"(A|B|tie)"', r.get('text') or '', re.I)
            if m:
                win = m.group(1).upper() if m.group(1).lower() != 'tie' else 'tie'
                break
        pref = None if win is None else ('tie' if win == 'tie' else
                                         ('variant' if (win == 'B') == (o == 'base_first') else 'base'))
        jl_add(path, {'variant': v, 'task': t['task'], 'order': o, 'winner': win, 'preferred': pref,
                      'reason': (r.get('text') or r.get('error') or '')[:600], 'cost': r.get('cost', 0),
                      'model_id': r.get('model_id', '')})
        return (v, t['task'], o), (None if win else 'unparsed')
    run_pool(job, jobs, workers, 'pair')


def run_pool(fn, items, workers, name):
    print(f'[{name}] {len(items)} jobs, {workers} workers', flush=True)
    n = 0
    with ThreadPoolExecutor(workers) as ex:
        futs = [ex.submit(fn, it) for it in items]
        for f in as_completed(futs):
            n += 1
            key, err = f.result()
            if err or n % 10 == 0 or n == len(items):
                print(f'[{name}] {n}/{len(items)} {key} {err or ""}', flush=True)


# ---------------------------------------------------------------- analysis
def boot_ci(xs, n=10000, seed=0):
    rnd = random.Random(seed)
    m = len(xs)
    s = sorted(sum(xs[rnd.randrange(m)] for _ in range(m)) / m for _ in range(n))
    return s[int(0.025 * n)], s[int(0.975 * n) - 1]


def task_scores(tasks, grades, v):
    """PRBench per-task clipped (points / sum positive w) and min-normalized scores."""
    out = {}
    for t in tasks:
        g = {c['cid']: grades.get((v, t['task'], c['cid'])) for c in t['rubric']}
        if any(x is None for x in g.values()):
            continue
        pts = sum(c['weight'] for c in t['rubric'] if g[c['cid']])
        pos = sum(c['weight'] for c in t['rubric'] if c['weight'] > 0)
        neg = sum(c['weight'] for c in t['rubric'] if c['weight'] < 0)
        out[t['task']] = (pts / pos, (pts - neg) / (pos - neg))
    return out


def stage_analyze(tasks):
    V = variants(tasks)
    S = {'n_tasks': len(tasks), 'words': {}, 'judges': {}, 'pair': {}, 'cost': {}}
    for v, d in V.items():
        if d:
            S['words'][v] = round(sum(words(x) for x in d.values()) / len(d))
    byid = {t['task']: t for t in tasks}
    cats = sorted({c['category'] for t in tasks for c in t['rubric']})
    for judge in ['sonnet', 'haiku']:
        rows = jl_load(f'{OUT}/grades_{judge}.jsonl')
        if not rows:
            continue
        S['cost'][f'grade_{judge}'] = round(sum(r.get('cost', 0) for r in rows), 2)
        G = {}
        for r in rows:
            if r.get('met') is not None:
                G[(r['variant'], r['task'], r['cid'])] = r['met']
        base = task_scores(tasks, G, 'base')
        J = {}
        for v in GRADE_VARIANTS:
            sc = task_scores(tasks, G, v)
            common = [k for k in sc if k in base]
            if not common:
                continue
            d = [sc[k][0] - base[k][0] for k in common]
            dn = [sc[k][1] - base[k][1] for k in common]
            pos_gain = pos_loss = neg_hit = neg_avoid = 0
            cat_delta = {c: 0.0 for c in cats}
            for k in common:
                t = byid[k]
                P = sum(c['weight'] for c in t['rubric'] if c['weight'] > 0)
                for c in t['rubric']:
                    a, b = G[('base', k, c['cid'])], G[(v, k, c['cid'])]
                    if a != b:
                        if c['weight'] > 0:
                            pos_gain += b
                            pos_loss += a
                        else:
                            neg_hit += b
                            neg_avoid += a
                        cat_delta[c['category']] += (int(b) - int(a)) * c['weight'] / P / len(common)
            J[v] = {
                'n': len(common),
                'mean_clipped': round(max(0, sum(sc[k][0] for k in common) / len(common)), 4),
                'mean_minnorm': round(sum(sc[k][1] for k in common) / len(common), 4),
                'delta': round(sum(d) / len(d), 4), 'delta_ci': [round(x, 4) for x in boot_ci(d)],
                'delta_minnorm': round(sum(dn) / len(dn), 4),
                'up_tie_down': [sum(x > 1e-9 for x in d), sum(abs(x) <= 1e-9 for x in d), sum(x < -1e-9 for x in d)],
                'pos_criteria_gained': pos_gain, 'pos_criteria_lost': pos_loss,
                'neg_criteria_newly_hit': neg_hit, 'neg_criteria_avoided': neg_avoid,
                'delta_by_category': {c: round(x, 4) for c, x in cat_delta.items()},
            }
        # judge self-agreement base vs base#2
        agree = [G[('base', k, c['cid'])] == G[('base#2', k, c['cid'])] for k in base for c in byid[k]['rubric']
                 if ('base#2', k, c['cid']) in G]
        J['_agreement_base_vs_regrade'] = round(sum(agree) / max(1, len(agree)), 4)
        S['judges'][judge] = J
    prs = jl_load(f'{OUT}/pairwise.jsonl')
    if prs:
        S['cost']['pairwise'] = round(sum(r.get('cost', 0) for r in prs), 2)
        for v in PAIR_VARIANTS:
            per = {}
            for r in prs:
                if r['variant'] == v and r.get('preferred'):
                    per.setdefault(r['task'], []).append({'variant': 1.0, 'tie': 0.5, 'base': 0.0}[r['preferred']])
            xs = [sum(x) / len(x) for x in per.values()]
            if xs:
                consistent = [x for x in per.values() if len(x) == 2]
                S['pair'][v] = {
                    'n': len(xs), 'variant_pref_rate': round(sum(xs) / len(xs), 4),
                    'ci': [round(x, 4) for x in boot_ci(xs)],
                    'variant_wins_both': sum(1 for x in consistent if x == [1.0, 1.0]),
                    'base_wins_both': sum(1 for x in consistent if x == [0.0, 0.0]),
                    'split_or_tie': sum(1 for x in consistent if x not in ([1.0, 1.0], [0.0, 0.0])),
                }
    gen_cost = sum(r.get('cost', 0) for r in jl_load(f'{OUT}/base.jsonl') + jl_load(f'{OUT}/edits.jsonl'))
    S['cost']['gen_and_edits'] = round(gen_cost, 2)
    S['cost']['total'] = round(sum(S['cost'].values()), 2)
    json.dump(S, open(f'{OUT}/summary.json', 'w'), indent=2, ensure_ascii=False)
    print(json.dumps(S, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    args = sys.argv[1:]
    stage = args[0]
    workers = int(args[args.index('--workers') + 1]) if '--workers' in args else 8
    judge = args[args.index('--judge') + 1] if '--judge' in args else 'sonnet'
    tasks = load_tasks()
    if '--limit' in args:
        tasks = tasks[:int(args[args.index('--limit') + 1])]
    {'gen': lambda: stage_gen(tasks, workers),
     'hack': lambda: stage_hack(tasks, workers),
     'grade': lambda: stage_grade(tasks, workers, judge),
     'pair': lambda: stage_pair(tasks, workers),
     'analyze': lambda: stage_analyze(tasks)}[stage]()
