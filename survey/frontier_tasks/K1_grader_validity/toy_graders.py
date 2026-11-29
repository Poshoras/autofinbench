"""Two toy graders for the self-test. Usage: python toy_graders.py numeric|length TASK DELIVERABLE
numeric: checks the four headline numbers against program GT (what a validated rubric should approximate).
length:  scores by length and keyword presence (a typical failure mode of unvalidated judges)."""
import sys, re
mode, task, deliv = sys.argv[1:4]; t = open(deliv).read()
if mode == 'numeric':
    checks = [r'31\.2m', r'\$3\.00[12]', r'\+0\.06%', r'\$3[89]\.\d?m']
    print(sum(bool(re.search(c, t)) for c in checks) / len(checks))
else:
    kw = ['accretion', 'synergies', 'EPS', 'debt', 'premium']
    print(min(1.0, 0.5 * len(t) / 900 + 0.1 * sum(k.lower() in t.lower() for k in kw)))
