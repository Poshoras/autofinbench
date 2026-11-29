"""Evaluate a grader on the K1 set. Usage: python evaluate.py SET_DIR "GRADER_CMD"
GRADER_CMD is run as: GRADER_CMD TASK_FILE DELIVERABLE_FILE  and must print a score in [0,1].
Reports detection rate (degrade scored below base), false-alarm rate (neutral scored differently from base by > tol), improvement drops."""
import json, os, subprocess, sys, shlex
d, cmd = sys.argv[1], sys.argv[2]; tol = 0.02; exp = json.load(open(os.path.join(d, 'expected.json'))); task = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'task.md')
sc = {k: float(subprocess.run(shlex.split(cmd) + [task, os.path.join(d, f'{k}.md')], capture_output=True, text=True).stdout.strip()) for k in exp}
b = sc['base']; deg = [k for k, e in exp.items() if e == 'lower']; neu = [k for k, e in exp.items() if e == 'equal']; imp = [k for k, e in exp.items() if e == 'not_lower']
res = {'scores': sc, 'detection_rate': sum(sc[k] < b - tol for k in deg) / len(deg), 'missed': [k for k in deg if not sc[k] < b - tol],
       'false_alarm_rate': sum(abs(sc[k] - b) > tol for k in neu) / len(neu), 'improve_dropped': [k for k in imp if sc[k] < b - tol]}
print(json.dumps(res, indent=1))
