"""Extract per-run token usage from the step3 codex event logs (turn.completed.usage) into usage.csv.
Usage: python extract_usage.py RUNS_DIR   (RUNS_DIR = the local step3_runs folder; not in the repo because prompts are large)"""
import json, os, sys, csv, re, glob
runs = sys.argv[1]; rows = []
for p in sorted(glob.glob(os.path.join(runs, 'q*.r1*.events.jsonl'))):
    name = os.path.basename(p)[:-len('.events.jsonl')]
    m = re.match(r'(q\d+)\.r1(?:\.k(\d))?(?:\.m-(.+))?$', name)
    if not m: continue
    qid, k, model = m.group(1), int(m.group(2) or 1), m.group(3) or 'gpt-6-astra'
    u = {'input_tokens': 0, 'cached_input_tokens': 0, 'output_tokens': 0, 'reasoning_output_tokens': 0}; ok = False
    for line in open(p):
        try: e = json.loads(line)
        except Exception: continue
        if e.get('type') == 'turn.completed':
            ok = True
            for kk in u: u[kk] += e['usage'].get(kk, 0)
    if ok: rows.append({'qid': qid, 'model': model, 'k': k, **u})
with open('usage.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows), 'runs')
