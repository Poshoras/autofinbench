"""Grade C2. Usage: python grade.py DIR  -> per-paraphrase C1 grade and robust success (all three correct)."""
import json, os, subprocess, sys
d = sys.argv[1]; C1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'C1_stale_quotes', 'grade.py'); res = {}
for p in ('p1', 'p2', 'p3'): res[p] = json.loads(subprocess.run([sys.executable, C1, os.path.join(d, p)], capture_output=True, text=True).stdout)['success']
print(json.dumps({'per_paraphrase': res, 'success': all(res.values())}))
