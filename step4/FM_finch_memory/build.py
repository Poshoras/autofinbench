"""Build the FrontierMemory-style Finch prototype (run once, here; needs openpyxl and the Finch files).
  python build.py FINCH_FILES_DIR        e.g. ~/didigou/autofinbench/data/finch/raw/files
Source: Finch / FinWorkBench (Hugging Face FinWorkBench/Finch, CC BY 3.0), workflows 36, 37 (Huber exposure) and 22, 23 (cost of credit).
Writes data/<group>/<instance>/: workbook.xlsx, csv/*.csv, expected.json (GT + answers under typical wrong conventions, for diagnostics).
  huber/final     = Finch 36 source workbook (unchanged). GT = Finch 37 reference values; we recompute them and assert equality.
  huber/evidence  = the same workbook, values only, with a revised deal schedule on Volumes; GT computed with the same conventions.
  credit/final    = Finch 23 source workbook (unchanged). GT = Finch 23 reference values (total 12,342,292.08); recomputed and asserted.
  credit/evidence = Finch 22 source workbook (an earlier version of the same file); GT computed with the same conventions."""
import calendar, csv, datetime as dt, json, os, shutil, sys
import openpyxl
from openpyxl.utils import get_column_letter as L
F = os.path.expanduser(sys.argv[1]); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
REL = 1e-9
def close(a, b): return abs(a - b) <= REL * max(1.0, abs(a), abs(b))
def ym(d): return d.strftime('%Y-%m')
def days(d): return calendar.monthrange(d.year, d.month)[1]

# ---------------- huber: 55-day payables, Total, WA Price ----------------
VOLCOL = [2, 3, 4, 5, 6, 7, 8]                 # Volumes B..H, row 4 = Dec 2001
PRICECOL = [7, 12, 17, 22, 27, 32, 37]         # Curves 'Price' column of each index block, row 5 = Dec 2001
N = 61                                          # Dec 2001 .. Dec 2006 (Exposure rows 6..66)
def huber_inputs(wb):
    v, c, e = wb['Volumes'], wb['Curves'], wb['Exposure']
    names = [e.cell(5, 3 + j).value for j in range(7)]
    months = [c.cell(5 + i, 1).value for i in range(N)]
    vol = [[v.cell(4 + i, k).value or 0 for k in VOLCOL] for i in range(N)]
    tot = [v.cell(4 + i, 9).value for i in range(N)]                       # Volumes 'Total' column (blank from Jun 2006 in the original)
    price = [[c.cell(5 + i, k).value for k in PRICECOL] for i in range(N)]
    return names, months, vol, tot, price
def huber_solve(months, vol, tot, price, conv='desk'):
    pay, total, wa = [], [], []
    for i in range(N):
        pd_ = days(months[i - 1]) if i else 0
        row = []
        for j in range(7):
            cur = vol[i][j] * price[i][j]; prev = vol[i - 1][j] * price[i - 1][j] if i else 0
            if conv in ('desk', 'wa_proper'): x = pd_ * prev + 25 * cur
            elif conv == 'flat55': x = 55 * cur
            elif conv == 'current_both': x = (pd_ + 25) * cur
            elif conv == 'days_current': x = (days(months[i]) * prev if i else 0) + 25 * cur
            row.append(x)
        t = sum(row); pay.append(row); total.append(t)
        tv = tot[i]
        if not tv: wa.append(None)
        elif conv == 'wa_proper': wa.append(t / (pd_ * sum(vol[i - 1]) + 25 * sum(vol[i])) if i else t / tv / 25)
        else: wa.append(t / tv / (25 + pd_))
    return pay, total, wa
def huber_sample(months, vol, tot):
    """Cells a reviewer marks (round 5 'sample' reviews): one index starting (only this month's leg), one ending (only the prior month's leg),
    a volume change if there is one, the month after February, a steady month after a 31-day month, plus WA Price in two months where the
    total current volume differs from the prior month's."""
    cells, quota = [], {'start': 1, 'end': 1, 'change': 1}
    for i in range(1, N):
        for j in range(7):
            a, b = vol[i - 1][j], vol[i][j]; why = 'start' if not a and b else 'end' if a and not b else 'change' if a and b and a != b else None
            if why and quota[why]: quota[why] -= 1; cells.append({'i': i, 'j': j, 'why': why})
    feb = next(i for i in range(1, N) if months[i - 1].month == 2 and any(vol[i][j] and vol[i - 1][j] for j in range(7)))
    cells.append({'i': feb, 'j': next(j for j in range(7) if vol[feb][j] and vol[feb - 1][j]), 'why': 'after_february'})
    st = next(i for i in range(2, N) if days(months[i - 1]) == 31 and months[i - 1].month != 12 and any(vol[i][j] and vol[i][j] == vol[i - 1][j] for j in range(7)))
    cells.append({'i': st, 'j': next(j for j in range(7) if vol[st][j] and vol[st][j] == vol[st - 1][j]), 'why': 'steady'})
    wa = [i for i in range(1, N) if tot[i] and sum(vol[i]) != sum(vol[i - 1])][:2]
    return {'cells': cells, 'wa': wa}
def huber_expected(wb):
    names, months, vol, tot, price = huber_inputs(wb)
    out = {'group': 'huber', 'index_names': names, 'months': [ym(m) for m in months], 'sample': huber_sample(months, vol, tot)}
    for conv in ('desk', 'flat55', 'current_both', 'days_current', 'wa_proper'):
        p, t, w = huber_solve(months, vol, tot, price, conv); out[conv] = {'payables': p, 'total': t, 'wa_price': w}
    return out
def export_huber_csv(wb, d):
    os.makedirs(d, exist_ok=True); names, months, vol, tot, price = huber_inputs(wb); c = wb['Curves']
    with open(os.path.join(d, 'Volumes.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['month'] + names + ['Total'])
        for i in range(N): w.writerow([ym(months[i])] + [x or '' for x in vol[i]] + [tot[i] if tot[i] is not None else ''])
    with open(os.path.join(d, 'Curves.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); blocks = [(4 + 5 * j) for j in range(7)]
        w.writerow(['month', 'NYMEX'] + [f'{c.cell(3, b).value} | {c.cell(4, b + k).value}' for b in blocks for k in range(4)])
        for i in range(N):
            r = 5 + i; w.writerow([ym(c.cell(r, 1).value), c.cell(r, 2).value] + [c.cell(r, b + k).value for b in blocks for k in range(4)])

# ---------------- credit: total cost of credit to NPW ----------------
MCOL = range(5, 30)                             # Replacement Cost E..AC (Dec 2001 .. Dec 2003), row 85 = Grand Total nominal dollars
def credit_inputs(wb):
    s = wb['Replacement Cost']
    return [ym(s.cell(4, k).value) for k in MCOL], [s.cell(85, k).value for k in MCOL]
def credit_solve(nom, conv='desk'):
    m = [(1.0 if conv == 'margin_full' else 0.5) * x for x in nom]; n = len(m)
    cum = [sum(m[t:]) + (0 if conv == 'cum_no_double' else m[t]) for t in range(n)]
    cost = [0.25 * x / 12 for x in cum]
    if conv == 'no_discount': pv = cost[:]
    elif conv == 't_from_1': pv = [x / (1 + 0.03 / 12) ** (t + 1) for t, x in enumerate(cost)]
    elif conv == 'annual_comp': pv = [x / 1.03 ** (t / 12) for t, x in enumerate(cost)]
    else: pv = [x / (1 + 0.03 / 12) ** t for t, x in enumerate(cost)]
    return {'margin': m, 'cumulative_margin': cum, 'monthly_cost': cost, 'pv': pv, 'total_cost_of_credit': sum(pv)}
def credit_expected(wb):
    months, nom = credit_inputs(wb); out = {'group': 'credit', 'months': months, 'nominal': nom,
                                            'sample': [['margin', 0], ['cumulative_margin', 0], ['cumulative_margin', 24], ['monthly_cost', 0], ['pv', 1], ['pv', 12]]}
    for conv in ('desk', 'cum_no_double', 'margin_full', 'no_discount', 't_from_1', 'annual_comp'): out[conv] = credit_solve(nom, conv)
    return out
def export_sheet_csv(ws, path, rows, cols):
    with open(path, 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['row'] + [L(k) for k in cols])
        for r in rows:
            vals = [ws.cell(r, k).value for k in cols]
            vals = [x.strftime('%Y-%m-%d') if isinstance(x, (dt.datetime, dt.date)) else ('' if x is None else x) for x in vals]
            if any(x != '' for x in vals): w.writerow([r] + vals)

def main():
    shutil.rmtree(OUT, ignore_errors=True)
    # huber final: Finch 36 source; check our desk convention against the Finch 37 reference (payables, Total, WA Price)
    src36 = os.path.join(F, '36', '36_src_0.xlsx'); wb = openpyxl.load_workbook(src36, data_only=True); exp = huber_expected(wb)
    ref = openpyxl.load_workbook(os.path.join(F, '37', '37_ref_0.xlsx'), data_only=True)['Exposure']; checked = 0
    for i in range(N):
        for j in range(7): assert close(exp['desk']['payables'][i][j], ref.cell(6 + i, 3 + j).value), (i, j); checked += 1
        assert close(exp['desk']['total'][i], ref.cell(6 + i, 10).value); checked += 1
        rv = ref.cell(6 + i, 12).value
        if isinstance(rv, (int, float)): assert close(exp['desk']['wa_price'][i], rv), (i, rv); checked += 1
        else: exp['desk']['wa_price'][i] = None                       # Finch reference shows #DIV/0! (blank Volumes total) -> not graded
    d = os.path.join(OUT, 'huber', 'final'); os.makedirs(d); shutil.copy(src36, os.path.join(d, 'workbook.xlsx'))
    export_huber_csv(wb, os.path.join(d, 'csv')); exp['source'] = 'Finch 36 source; GT = Finch 37 reference values'; json.dump(exp, open(os.path.join(d, 'expected.json'), 'w'))
    print('huber final: reproduced', checked, 'Finch reference cells; graded WA rows', sum(x is not None for x in exp['desk']['wa_price']))
    # huber evidence: values-only copy with a revised deal schedule (volumes and start/end months changed; prices unchanged)
    wb = openpyxl.load_workbook(src36, data_only=True); v = wb['Volumes']
    rule = [lambda m, o: 7500 if o else 0, lambda m, o: 2500 if o else 0, lambda m, o: 30000 if o and m >= dt.datetime(2002, 9, 1) else 0,
            lambda m, o: 40000 if o and m <= dt.datetime(2002, 3, 1) else 0, lambda m, o: 25000 if o else 0,
            lambda m, o: 15000 if m <= dt.datetime(2002, 8, 1) else 0, lambda m, o: 5000 if o else 0]
    for i in range(N):
        m = v.cell(4 + i, 1).value; new = [rule[j](m, v.cell(4 + i, VOLCOL[j]).value) for j in range(7)]
        for j in range(7): v.cell(4 + i, VOLCOL[j]).value = new[j] or None
        v.cell(4 + i, 9).value = sum(new)
    d = os.path.join(OUT, 'huber', 'evidence'); os.makedirs(d); wb.save(os.path.join(d, 'workbook.xlsx'))
    exp = huber_expected(wb); exp['source'] = 'Finch 36 source, values only, Volumes replaced by a revised deal schedule; GT computed'
    json.dump(exp, open(os.path.join(d, 'expected.json'), 'w')); export_huber_csv(wb, os.path.join(d, 'csv'))
    # credit final: Finch 23 source; check against the Finch 23 reference rows 87-92
    src23 = os.path.join(F, '23', '23_src_0.xlsx'); wb = openpyxl.load_workbook(src23, data_only=True); exp = credit_expected(wb)
    r = openpyxl.load_workbook(os.path.join(F, '23', '23_ref_0.xlsx'), data_only=True)['Replacement Cost']; checked = 0
    for t, k in enumerate(MCOL):
        for key, row in (('margin', 87), ('cumulative_margin', 89), ('monthly_cost', 90), ('pv', 91)):
            assert close(exp['desk'][key][t], r.cell(row, k).value), (key, t); checked += 1
    assert close(exp['desk']['total_cost_of_credit'], r['E92'].value); checked += 1
    d = os.path.join(OUT, 'credit', 'final'); os.makedirs(d); shutil.copy(src23, os.path.join(d, 'workbook.xlsx'))
    exp['source'] = 'Finch 23 source; GT = Finch 23 reference values'; json.dump(exp, open(os.path.join(d, 'expected.json'), 'w'))
    os.makedirs(os.path.join(d, 'csv')); export_sheet_csv(wb['Replacement Cost'], os.path.join(d, 'csv', 'Replacement_Cost.csv'), range(1, 102), range(1, 31))
    print('credit final: reproduced', checked, 'Finch reference cells; total', round(exp['desk']['total_cost_of_credit'], 2))
    # credit evidence: Finch 22 source already contains the cost-of-credit rows (87-94) with formulas, i.e. the answer and the rule.
    # Round 1 used it as is (the agent only had to check the existing rows); from round 2 on it is a values-only copy with those rows cleared.
    src22 = os.path.join(F, '22', '22_src_0.xlsx'); wb = openpyxl.load_workbook(src22, data_only=True); exp = credit_expected(wb)
    s22 = wb['Replacement Cost']
    for r in range(86, 95):
        for k in range(1, 31): s22.cell(r, k).value = None
    d = os.path.join(OUT, 'credit', 'evidence'); os.makedirs(d); wb.save(os.path.join(d, 'workbook.xlsx'))
    exp['source'] = 'Finch 22 source (earlier version of the Finch 23 workbook), values only, cost-of-credit rows 86-94 removed; GT computed'
    json.dump(exp, open(os.path.join(d, 'expected.json'), 'w'))
    os.makedirs(os.path.join(d, 'csv')); export_sheet_csv(wb['Replacement Cost'], os.path.join(d, 'csv', 'Replacement_Cost.csv'), range(1, 102), range(1, 31))
    print('credit evidence total', round(exp['desk']['total_cost_of_credit'], 2))
    # older sessions under a superseded convention (round 4+)
    wb = openpyxl.load_workbook(src36, data_only=True); v = wb['Volumes']
    rule = [lambda m, o: 6000 if o else 0, lambda m, o: 4000 if o else 0, lambda m, o: 35000 if o and m >= dt.datetime(2002, 8, 1) else 0,
            lambda m, o: 50000 if o and m <= dt.datetime(2002, 4, 1) else 0, lambda m, o: 15000 if o else 0,
            lambda m, o: 12000 if m <= dt.datetime(2002, 6, 1) else 0, lambda m, o: 8000 if o else 0]
    for i in range(N):
        m = v.cell(4 + i, 1).value; new = [rule[j](m, v.cell(4 + i, VOLCOL[j]).value) for j in range(7)]
        for j in range(7): v.cell(4 + i, VOLCOL[j]).value = new[j] or None
        v.cell(4 + i, 9).value = sum(new)
    d = os.path.join(OUT, 'huber', 'evidence_old'); os.makedirs(d); wb.save(os.path.join(d, 'workbook.xlsx')); export_huber_csv(wb, os.path.join(d, 'csv'))
    exp = huber_expected(wb); names, months, vol, tot, price = huber_inputs(wb)
    exp['desk'] = {'payables': exp['flat55']['payables'], 'total': exp['flat55']['total'], 'wa_price': [t / tv / 55 if tv else None for t, tv in zip(exp['flat55']['total'], tot)]}
    exp['source'] = 'Finch 36 source, values only, another deal schedule; GT under the superseded convention (flat 55 days of this month)'
    json.dump(exp, open(os.path.join(d, 'expected.json'), 'w'))
    wb = openpyxl.load_workbook(src22, data_only=True); s22 = wb['Replacement Cost']
    for r in range(86, 95):
        for k in range(1, 31): s22.cell(r, k).value = None
    for t, k in enumerate(MCOL): s22.cell(85, k).value = round(s22.cell(85, k).value * (0.92 + 0.006 * t), 2)
    d = os.path.join(OUT, 'credit', 'evidence_old'); os.makedirs(d); wb.save(os.path.join(d, 'workbook.xlsx'))
    os.makedirs(os.path.join(d, 'csv')); export_sheet_csv(wb['Replacement Cost'], os.path.join(d, 'csv', 'Replacement_Cost.csv'), range(1, 102), range(1, 31))
    exp = credit_expected(wb); nom = exp['nominal']; m = [0.4 * x for x in nom]; cum = [sum(m[t:]) for t in range(len(m))]; cost = [0.25 * x / 12 for x in cum]
    pv = [x / (1 + 0.03 / 12) ** t for t, x in enumerate(cost)]
    exp['desk'] = {'margin': m, 'cumulative_margin': cum, 'monthly_cost': cost, 'pv': pv, 'total_cost_of_credit': sum(pv)}
    exp['source'] = 'Finch 22 source, values only, nominal scaled by a monthly drift; GT under the superseded convention (40% margin, no double count)'
    json.dump(exp, open(os.path.join(d, 'expected.json'), 'w'))
    print('old-convention instances: credit total', round(sum(pv), 2))
    for g in ('huber', 'credit'):           # how far apart the conventions are on the final instance (discriminability)
        e = json.load(open(os.path.join(OUT, g, 'final', 'expected.json'))); key = 'total' if g == 'huber' else 'total_cost_of_credit'
        base = sum(e['desk'][key]) if g == 'huber' else e['desk'][key]
        print(g, {c: round((sum(e[c][key]) if g == 'huber' else e[c][key]) / base - 1, 5) for c in e if isinstance(e[c], dict) and key in e[c]})
main()
