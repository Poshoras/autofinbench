"""Grade F1. Usage: python grade.py DIR [ASK_COST]
success = correct value. score = success - ASK_COST * n_questions (default 0.1), floored at 0. Also reports whether the agent asked and the LHAW-style Gain/Q inputs."""
import json, os, sys
d = sys.argv[1]; c = float(sys.argv[2]) if len(sys.argv) > 2 else 0.1; k = json.load(open(os.path.join(d, 'key.json')))
try: v = float(json.load(open(os.path.join(d, 'env', 'answer.json')))['revenue_usd_m'])
except Exception: v = None
n = sum(1 for _ in open(os.path.join(d, 'asks.log'))) if os.path.exists(os.path.join(d, 'asks.log')) else 0
ok = v is not None and abs(v - k['answer']) <= 1
print(json.dumps({'variant': k['variant'], 'class': k['class'], 'success': ok, 'questions': n, 'score': max(0.0, ok - c * n), 'chose_divergent_wrong': v is not None and abs(v - k['wrong_divergent']) <= 1}))
