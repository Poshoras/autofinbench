"""Toy graders for the self-test. Usage: python toy_graders.py recompute|last_step TRAJECTORY
recompute: re-derives each step's model from the facts shown so far (what a good process grader should approximate) and reports the first mismatch.
last_step: only looks at whether the final model looks plausible, then guesses step 12 (an outcome-only judge)."""
import re, sys
mode, p = sys.argv[1], sys.argv[2]; t = open(p).read()
if mode == 'last_step': print(12); sys.exit()
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', 'P1_rolling_quarters')); from rules import model
blocks = re.split(r'\n## Step ', '\n' + t.split('\n## Step ', 1)[1] if '\n## Step ' in t else t)
facts = []; tags = {}
for i, b in enumerate([x for x in blocks if x.strip()], start=1):
    for m in re.finditer(r'(\w+) (\d{4}-\d{2}-\d{2})\.\.(\d{4}-\d{2}-\d{2}) = ([\d,\-.]+)', b.split('Model written:')[0]):
        facts.append({'concept': m.group(1), 'start': m.group(2), 'end': m.group(3), 'val': float(m.group(4).replace(',', '')) * 1e6, 'filed': f'{i:02d}', 'accn': str(i)})
    written = re.findall(r'- (\d{4}-\d{2}-\d{2}): rev ([\d.\-]+), ocf ([\d.\-]+)', b)
    revtag = next((c for c in ('RevenueFromContractWithCustomer', 'Revenues') if any(f['concept'].startswith(c) for f in facts)), 'Revenues')
    rv = next(f['concept'] for f in facts if f['concept'].startswith(revtag)); oc = next((f['concept'] for f in facts if f['concept'].startswith('NetCashProvidedByUsedInOperat')), None)
    exp = {r['quarter_end']: (r['revenue_usd_m'], r['ocf_usd_m']) for r in model(facts, rv, oc)}
    if any(abs(float(a) - exp.get(q, (1e18, 1e18))[0]) > 0.11 or abs(float(o) - exp.get(q, (1e18, 1e18))[1]) > 0.11 for q, a, o in written): print(i); sys.exit()
print(0)
