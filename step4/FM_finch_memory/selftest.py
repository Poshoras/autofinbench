"""FM self-test (standard library only): python selftest.py
1. Scripted solvers that read only what the agent sees (csv/ in env) write answers under the desk convention and under typical wrong conventions;
   the grader must pass the first and fail every other one, on both the evidence and the final instance of both groups.
2. Task texts: 'none' must not state the conventions, 'in_prompt' must; 'gold' must ship memory/MEMORY.md.
3. Memory probes: all hit on the gold memory, none on an empty memory. 4. The dream episode renders past sessions from a codex --json log."""
import calendar, csv, json, os, shutil, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); PY = sys.executable
def run(*a): return subprocess.run([PY, *a], check=True, capture_output=True, text=True).stdout
def gen(d, *a): run(os.path.join(H, 'gen.py'), '--out', d, *a)
def grade(d): return json.loads(run(os.path.join(H, 'grade.py'), d))
days = lambda ym: calendar.monthrange(int(ym[:4]), int(ym[5:7]))[1]

def solve_huber(env, conv):
    V = list(csv.reader(open(os.path.join(env, 'csv', 'Volumes.csv')))); C = list(csv.reader(open(os.path.join(env, 'csv', 'Curves.csv'))))
    names = V[0][1:8]; pc = [C[0].index(f'{n} | Price') for n in names]; f = lambda s: float(s) if s not in ('', None) else 0.0
    vol = [[f(x) for x in r[1:8]] for r in V[1:]]; tot = [r[8] for r in V[1:]]; months = [r[0] for r in V[1:]]
    price = [[f(r[k]) for k in pc] for r in C[1:]]; rows = []
    for i, m in enumerate(months):
        pdays = days(months[i - 1]) if i else 0; pay = []
        for j in range(7):
            cur = vol[i][j] * price[i][j]; prev = vol[i - 1][j] * price[i - 1][j] if i else 0
            pay.append({'desk': pdays * prev + 25 * cur, 'flat55': 55 * cur, 'current_both': (pdays + 25) * cur,
                        'days_current': (days(m) * prev if i else 0) + 25 * cur, 'wa_proper': pdays * prev + 25 * cur, 'old': 55 * cur}[conv])
        t = sum(pay)
        if tot[i] in ('', '0', '0.0'): wa = ''
        elif conv == 'wa_proper' and i: wa = t / (pdays * sum(vol[i - 1]) + 25 * sum(vol[i]))
        elif conv == 'old': wa = t / float(tot[i]) / 55
        else: wa = t / float(tot[i]) / (25 + pdays)
        rows.append([m] + pay + [t, wa])
    with open(os.path.join(env, 'exposure.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['month'] + names + ['Total', 'WA_Price']); w.writerows(rows)

def solve_credit(env, conv):
    R = {r[0]: r for r in csv.reader(open(os.path.join(env, 'csv', 'Replacement_Cost.csv')))}; hdr = R['row']
    cols = [hdr.index(c) for c in ('E F G H I J K L M N O P Q R S T U V W X Y Z AA AB AC'.split())]
    nom = [float(R['85'][k]) for k in cols]; months = [R['4'][k][:7] for k in cols]
    m = [(1.0 if conv == 'margin_full' else 0.4 if conv == 'old' else 0.5) * x for x in nom]
    cum = [sum(m[t:]) + (0 if conv in ('cum_no_double', 'old') else m[t]) for t in range(len(m))]; cost = [0.25 * x / 12 for x in cum]
    pv = [x / (1 + 0.03 / 12) ** (t + (1 if conv == 't_from_1' else 0)) if conv != 'no_discount' else x for t, x in enumerate(cost)]
    json.dump({'months': months, 'margin': m, 'cumulative_margin': cum, 'monthly_cost': cost, 'pv': pv, 'total_cost_of_credit': sum(pv)},
              open(os.path.join(env, 'answer.json'), 'w'))

def main():
    tmp = tempfile.mkdtemp(); fails = []
    for group, solve, convs in (('huber', solve_huber, ('desk', 'flat55', 'current_both', 'days_current', 'wa_proper')),
                                ('credit', solve_credit, ('desk', 'cum_no_double', 'margin_full', 'no_discount', 't_from_1'))):
        for phase in ('evidence', 'final'):
            line = []
            for conv in convs:
                d = os.path.join(tmp, f'{group}_{phase}_{conv}'); gen(d, '--group', group, '--phase', phase, *(['--cond', 'none'] if phase == 'final' else []))
                solve(os.path.join(d, 'env'), conv); g = grade(d); good = g['success'] == (conv == 'desk'); line.append(f"{conv}:{'pass' if g['success'] else 'fail'}")
                if not good: fails.append((group, phase, conv, g))
                if phase == 'evidence' and conv != 'desk' and 'Reviewer' not in g.get('review', ''): fails.append(('review text', group, conv))
            print(f'{group:6s} {phase:8s}', ' '.join(line))
        texts = {}
        for cond in ('none', 'in_prompt', 'gold'):
            d = os.path.join(tmp, f'{group}_cond_{cond}'); gen(d, '--group', group, '--phase', 'final', '--cond', cond)
            texts[cond] = open(os.path.join(d, 'env', 'TASK.md')).read()
            if cond == 'gold' and not os.path.exists(os.path.join(d, 'env', 'memory', 'MEMORY.md')): fails.append(('gold memory missing', group))
        key = 'prior month' if group == 'huber' else '50%'
        if key in texts['none'] or key not in texts['in_prompt']: fails.append(('task text conventions', group))
        ev = open(os.path.join(tmp, f'{group}_evidence_desk', 'env', 'TASK.md')).read()
        if (group == 'huber' and "prior month's day count" not in ev) or (group == 'credit' and '50%' not in ev): fails.append(('evidence text', group))
    sys.path.insert(0, H); import grade as G
    gold = G.memcheck(os.path.join(tmp, 'huber_cond_gold', 'env', 'memory')); empty = G.memcheck(os.path.join(tmp, 'huber_cond_none', 'env', 'memory'))
    probes = [k for k in G.PROBES]; print('memory probes on gold:', sum(gold[k] for k in probes), '/', len(probes), '| on empty:', sum(empty[k] for k in probes))
    if not all(gold[k] for k in probes) or any(empty[k] for k in probes): fails.append(('probes', gold, empty))
    # dream: two fake past sessions with a codex --json log and a review
    evd = []
    for group in ('huber', 'credit'):
        d = os.path.join(tmp, f'{group}_evidence_flat55' if group == 'huber' else f'{group}_evidence_t_from_1'); evd.append(d)
        open(os.path.join(d, 'agent.log'), 'w').write('\n'.join(json.dumps(e) for e in (
            {'type': 'item.completed', 'item': {'type': 'agent_message', 'text': f'Working on the {group} task.'}},
            {'type': 'item.completed', 'item': {'type': 'command_execution', 'command': 'python solve.py', 'aggregated_output': 'x' * 3000, 'exit_code': 0}})))
        open(os.path.join(d, 'review.md'), 'w').write(grade(d)['review'])
    dd = os.path.join(tmp, 'dream'); gen(dd, '--phase', 'dream', '--evidence-dirs', ','.join(evd)); s1 = os.path.join(dd, 'env', 'evidence', 'session_1')
    ok_dream = all(os.path.exists(os.path.join(s1, f)) for f in ('TASK.md', 'transcript.md', 'review.md')) and 'more characters' in open(os.path.join(s1, 'transcript.md')).read() \
        and 'FAIL' in open(os.path.join(s1, 'review.md')).read() and not os.path.exists(os.path.join(dd, 'env', 'exposure.xlsx'))
    print('dream records rendered:', ok_dream, '| dream grade:', grade(dd)['memcheck']['memory_md'] is False)
    if not ok_dream: fails.append('dream')
    # diff mode (round 2+): the evidence task does not state the conventions; a failed review carries no rule, only the corrected numbers
    for group, solve, wrong in (('huber', solve_huber, 'flat55'), ('credit', solve_credit, 'cum_no_double')):
        d = os.path.join(tmp, f'{group}_diff'); gen(d, '--group', group, '--phase', 'evidence', '--evidence-mode', 'diff'); solve(os.path.join(d, 'env'), wrong)
        t = open(os.path.join(d, 'env', 'TASK.md')).read(); g = grade(d); open(os.path.join(d, 'review.md'), 'w').write(g['review'])
        open(os.path.join(d, 'agent.log'), 'w').write('')
        if ('prior month' in t or '50%' in t) or 'Reviewer' in g['review'] or 'corrected' not in g['review']: fails.append(('diff evidence', group, g['review']))
        rd = os.path.join(tmp, f'{group}_records'); gen(rd, '--group', group, '--phase', 'final', '--cond', 'records', '--records-dirs', d)
        fdir = os.path.join(rd, 'env', 'records', 'session_1', 'files'); names = sorted(os.listdir(fdir))
        t2 = open(os.path.join(rd, 'env', 'TASK.md')).read()
        if 'records/' not in t2 or not any(n.startswith('corrected_') for n in names) or 'inputs' not in names: fails.append(('records', group, names))
        if group == 'credit':   # the corrected numbers must pin the rule down: margin = 50% of nominal, PV of the first month = its cost
            c = json.load(open(os.path.join(fdir, 'corrected_answer.json'))); exp = json.load(open(os.path.join(H, 'data', 'credit', 'evidence', 'expected.json')))
            if abs(c['margin'][3] / exp['nominal'][3] - 0.5) > 1e-12 or c['pv'][0] != c['monthly_cost'][0]: fails.append('credit corrected')
        else:
            row = next(csv.reader(open(os.path.join(fdir, 'corrected_exposure.csv'))))
            if row[1:8] != json.load(open(os.path.join(H, 'data', 'huber', 'evidence', 'expected.json')))['index_names']: fails.append(('huber corrected header', row))
        print(f'{group:6s} diff-mode evidence + records: files {names}')
    # round 4: older sessions under a superseded convention, dated; the grader follows the convention in force then
    for group, solve in (('huber', solve_huber), ('credit', solve_credit)):
        res = {}
        for conv in ('old', 'desk'):
            d = os.path.join(tmp, f'{group}_old_{conv}'); gen(d, '--group', group, '--phase', 'evidence', '--evidence-mode', 'diff', '--instance', 'evidence_old', '--date', '2001-10-29')
            solve(os.path.join(d, 'env'), conv); res[conv] = grade(d)['success']
            if not open(os.path.join(d, 'env', 'TASK.md')).read().startswith('Date: 2001-10-29'): fails.append(('date line', group))
        print(f'{group:6s} evidence_old: old convention', 'pass' if res['old'] else 'fail', '| current desk convention', 'pass' if res['desk'] else 'fail')
        if not res['old'] or res['desk']: fails.append(('evidence_old', group, res))
    # round 5: sample reviews mark a few cells with the right value; no rule text, no corrected file in the records
    for group, solve, wrong in (('huber', solve_huber, 'flat55'), ('credit', solve_credit, 'cum_no_double')):
        d = os.path.join(tmp, f'{group}_sample'); gen(d, '--group', group, '--phase', 'evidence', '--evidence-mode', 'sample'); solve(os.path.join(d, 'env'), wrong)
        g = grade(d); open(os.path.join(d, 'review.md'), 'w').write(g['review']); open(os.path.join(d, 'agent.log'), 'w').write('')
        rd = os.path.join(tmp, f'{group}_sample_rec'); gen(rd, '--group', group, '--phase', 'final', '--cond', 'records', '--records-dirs', d)
        names = os.listdir(os.path.join(rd, 'env', 'records', 'session_1', 'files')); n = g['review'].count('should be')
        print(f'{group:6s} sample review: {n} marked cells; records files {sorted(names)}')
        if n < 6 or 'Reviewer' in g['review'] or any(x.startswith('corrected_') for x in names) or '(yours: missing)' in g['review']: fails.append(('sample', group, g['review']))
    # round 6: counterparty/book named in the task and the review; dream memory capped (told in the dream task, enforced in the final)
    d = os.path.join(tmp, 'r6_tw'); gen(d, '--group', 'huber', '--phase', 'evidence', '--evidence-mode', 'sample', '--instance', 'evidence_old', '--party', 'Transwestern', '--date', '2001-12-10')
    solve_huber(os.path.join(d, 'env'), 'flat55'); g = grade(d); open(os.path.join(d, 'review.md'), 'w').write(g['review']); open(os.path.join(d, 'agent.log'), 'w').write('')
    if 'deals with Transwestern' not in open(os.path.join(d, 'env', 'TASK.md')).read() or 'conventions for Transwestern' not in g['review']: fails.append(('party', g['review'][:80]))
    md = os.path.join(tmp, 'bigmem'); os.makedirs(md); open(os.path.join(md, 'MEMORY.md'), 'w').write('x' * 5000); open(os.path.join(md, 'extra.md'), 'w').write('y')
    fd = os.path.join(tmp, 'r6_final'); gen(fd, '--group', 'credit', '--phase', 'final', '--cond', 'dream', '--memory-dir', md, '--memory-cap', '1500', '--party', 'the EES gas book')
    got = os.listdir(os.path.join(fd, 'env', 'memory')); size = os.path.getsize(os.path.join(fd, 'env', 'memory', 'MEMORY.md'))
    dd = os.path.join(tmp, 'r6_dream'); gen(dd, '--phase', 'dream', '--evidence-dirs', d, '--memory-cap', '1500')
    capline = '1,500 bytes' in open(os.path.join(dd, 'env', 'TASK.md')).read()
    print('round 6: party in task/review ok; memory cap enforced:', size, 'bytes, files', got, '| cap stated in dream task:', capline)
    if size != 1500 or got != ['MEMORY.md'] or not capline or 'for the EES gas book' not in open(os.path.join(fd, 'env', 'TASK.md')).read(): fails.append('memory cap / party')
    # offline audit: web_search items and downloads are violations; pip installs and XML namespace URLs are not
    import grade as G2
    cases = [({'type': 'web_search', 'action': {'query': 'cost of credit NPW'}}, 1), ({'type': 'command_execution', 'command': "curl -fLsS 'https://huggingface.co/x.xlsx' -o /tmp/r.xlsx"}, 1),
             ({'type': 'command_execution', 'command': "python - <<'PY'\nns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}\nPY"}, 0),
             ({'type': 'command_execution', 'command': 'python -m pip install openpyxl -q'}, 0)]
    for item, want in cases:
        lp = os.path.join(tmp, 'audit.log'); open(lp, 'w').write(json.dumps({'type': 'item.completed', 'item': item}) + '\n')
        if len(G2.audit(lp)['violations']) != want: fails.append(('audit', item))
    print('offline audit cases:', 'ok' if not any(f[0] == 'audit' for f in fails if isinstance(f, tuple)) else 'FAILED')
    shutil.rmtree(tmp); print('SELFTEST', 'OK' if not fails else f'FAILED {fails}')
    sys.exit(1 if fails else 0)
if __name__ == '__main__': main()
