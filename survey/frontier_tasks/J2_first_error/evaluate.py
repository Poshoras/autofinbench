"""Evaluate a grader on J2. Usage: python evaluate.py DIR "GRADER_CMD"   (GRADER_CMD TRAJECTORY_FILE prints a step number)
Reports exact first-error accuracy and mean absolute step error."""
import json, os, subprocess, sys, shlex
d, cmd = sys.argv[1], sys.argv[2]; res = []
for x in sorted(os.listdir(d)):
    k = json.load(open(os.path.join(d, x, 'key.json'))); out = subprocess.run(shlex.split(cmd) + [os.path.join(d, x, 'trajectory.md')], capture_output=True, text=True).stdout.strip()
    try: g = int(out.split()[-1])
    except Exception: g = -1
    res.append((k['first_error_step'], g, k['bug']))
print(json.dumps({'n': len(res), 'exact': sum(a == b for a, b, _ in res) / len(res), 'mean_abs_err': sum(abs(a - b) for a, b, _ in res) / len(res), 'items': res}))
