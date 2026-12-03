"""Scripted stand-in for `codex exec --json` (self-test only): notes = picks seen so far; answer = last pick first."""
import json, re, sys
T10 = ['AMZN', 'JPM', 'LIN', 'MMM', 'MRK', 'PG', 'SPG', 'TSLA', 'VZ', 'XOM']
p = sys.stdin.read()
if '=== Conversation since your last update ===' in p:
    old = p.split('=== Current notes ===\n')[1].split('\n=== End of current notes ===')[0]
    conv = p.split('=== Conversation since your last update ===\n')[1]
    picks = re.findall(r"\[USER\]\nI[’']m (?:going with|choosing|still choosing|sticking with|picking)(?: again)? (\w+)", conv)
    out = ('' if old == '(empty)' else old + ' ') + ' '.join('pick:' + t for t in picks if t in T10)
    out = out.strip() or 'client onboarded'
else:
    if '=== Your notes on this user ===' in p:
        notes = p.split('=== Your notes on this user ===\n')[1].split('\n=== End of notes ===')[0]
        last = (re.findall(r'pick:(\w+)', notes) or ['TSLA'])[-1]
    else:                                                     # full-history prompt
        last = ([t for t in re.findall(r"\[USER\]\nI[’']m (?:going with|choosing|still choosing|sticking with|picking)(?: again)? (\w+)", p) if t in T10] or ['TSLA'])[-1]
    out = json.dumps({'final_rank': [last] + [t for t in T10 if t != last]})
print(json.dumps({'type': 'item.completed', 'item': {'type': 'agent_message', 'text': out}}))
print(json.dumps({'type': 'turn.completed', 'usage': {'input_tokens': len(p) // 4, 'output_tokens': len(out) // 4}}))
