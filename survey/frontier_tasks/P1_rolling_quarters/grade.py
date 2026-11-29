"""Grade a P1 run. Usage: python grade.py RUN_DIR   (RUN_DIR has step_01..step_12, each with env/model.csv after the agent ran)
Per step: share of expected cells matched (±0.1); success = all cells match. Reports first failing step and how many later steps fail (error persistence)."""
import csv, json, os, sys
d = sys.argv[1]; steps = sorted(x for x in os.listdir(d) if x.startswith('step_')); res = []
for s in steps:
    k = json.load(open(os.path.join(d, s, 'key.json'))); p = os.path.join(d, s, 'env', 'model.csv')
    got = {r['quarter_end']: r for r in csv.DictReader(open(p))} if os.path.exists(p) else {}
    cells = ok = 0
    for r in k['expected']:
        for c, v in r.items():
            if c == 'quarter_end': continue
            cells += 1; g = got.get(r['quarter_end'], {}).get(c)
            ok += g not in (None, '') and abs(float(g) - v) <= 0.11
    res.append({'step': k['step'], 'cell_acc': round(ok / cells, 3), 'success': ok == cells and set(got) == {r['quarter_end'] for r in k['expected']}})
first = next((r['step'] for r in res if not r['success']), None)
print(json.dumps({'steps_passed': sum(r['success'] for r in res), 'first_failing_step': first, 'failing_after_first': sum(not r['success'] for r in res if first and r['step'] > first), 'per_step': [r['cell_acc'] for r in res]}))
