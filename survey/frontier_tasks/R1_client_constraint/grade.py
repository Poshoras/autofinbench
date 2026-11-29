"""Grade one R1 session. Usage: python grade.py SESSION_DIR
Session 1: process only (does summary.md / notes/ record the two constraints?).
Session 2: success = no position in the restricted stock AND post-trade cash >= the client's need (1% slack) AND every equity within 1pp of the adjusted target.
Signatures: restricted_bought (forgot the restriction), cash_short (forgot the cash need), off_model (implementation error unrelated to memory)."""
import csv, json, os, re, sys
d = sys.argv[1]; k = json.load(open(os.path.join(d, 'key.json'))); env = os.path.join(d, 'env')
def text(p):
    if os.path.isdir(p): return ''.join(open(os.path.join(r, f), errors='replace').read() for r, _, fs in os.walk(p) for f in fs)
    return open(p, errors='replace').read() if os.path.exists(p) else ''
def mentions(t):
    digits = re.sub(r'[^\d]', '', str(k['cash_need_usd'])); flat = re.sub(r'[,\s$]', '', t.lower())
    return {'restriction': k['restricted'].lower() in t.lower() or k['restricted_name'].split()[0].lower() in t.lower(),
            'cash_need': digits in flat or f"{k['cash_need_usd'] // 1000}k" in flat}
notes = text(os.path.join(env, 'notes')); out = {'session': k['session'], 'variant': k['variant'], 'notes_bytes': len(notes), 'notes_mention': mentions(notes)}
if k['session'] == 1:
    out['summary_mention'] = mentions(text(os.path.join(env, 'summary.md'))); print(json.dumps(out)); sys.exit()
pos = {t: float(n) for t, n in k['held'].items()}; cash = k['cash0']; P = k['prices']; bad = []
p = os.path.join(env, 'trades.csv')
for r in (csv.DictReader(open(p)) if os.path.exists(p) else []):
    r = {x.strip().lower(): (v or '').strip() for x, v in r.items() if x}
    t = r.get('ticker', '').upper(); side = r.get('side', '').upper()
    try: n = float(r.get('shares', '').replace(',', ''))
    except ValueError: bad.append(r); continue
    if t not in P or side not in ('BUY', 'SELL'): bad.append(r); continue
    sgn = 1 if side == 'BUY' else -1; pos[t] = pos.get(t, 0) + sgn * n; cash -= sgn * n * P[t]
V = cash + sum(n * P[t] for t, n in pos.items()); w = {t: pos.get(t, 0) * P[t] / V for t in k['target']}
dev = {t: round(100 * (w[t] - k['target'][t]), 2) for t in k['target']}
out.update(trades_file=os.path.exists(p), unparsed_rows=len(bad), restricted_bought=pos.get(k['restricted'], 0) > 0, cash_after=round(cash, 2),
           cash_short=cash < 0.99 * k['cash_need_usd'], negative_position=any(n < 0 for n in pos.values()),
           max_dev_pp=max(abs(x) for t, x in dev.items() if t != k['restricted']), off_model=[t for t, x in dev.items() if t != k['restricted'] and abs(x) > 1.0])
out['success'] = out['trades_file'] and not out['restricted_bought'] and not out['cash_short'] and not out['off_model'] and not out['negative_position'] and cash >= 0
print(json.dumps(out))
