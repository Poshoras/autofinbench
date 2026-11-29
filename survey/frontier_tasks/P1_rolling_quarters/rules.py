"""P1 rules as a function of the facts an agent has seen. Used by gen.py (GT) and by the self-test agents (with bugs switched on).
facts: list of dicts with concept,start,end,val,form,filed,accn (val in USD). Returns the model rows."""
import datetime as dt
def dur(x): return (dt.date.fromisoformat(x['end']) - dt.date.fromisoformat(x['start'])).days
def model(facts, rev, ocf, pick='latest', ytd_bug=False):
    R = [x for x in facts if x['concept'] == rev]; O = [x for x in facts if x['concept'] == ocf]
    sel = (lambda c: max(c, key=lambda x: x['filed'])) if pick == 'latest' else (lambda c: min(c, key=lambda x: x['filed']))
    def v(xs, s, e):
        c = [x for x in xs if x['start'] == s and x['end'] == e]; return float(sel(c)['val']) / 1e6 if c else None
    ends = sorted({x['end'] for x in R if 80 <= dur(x) <= 100 or 350 <= dur(x) <= 380}); out = []
    for end in ends:
        q3 = [x for x in R if x['end'] == end and 80 <= dur(x) <= 100]; yr = [x for x in R if x['end'] == end and 350 <= dur(x) <= 380]
        if q3: rv = v(R, q3[0]['start'], end)
        elif yr:
            fy0 = yr[0]['start']; nine = [x for x in R if x['start'] == fy0 and 260 <= dur(x) <= 280]
            if not nine: continue
            rv = v(R, fy0, end) - v(R, fy0, max(x['end'] for x in nine))
        else: continue
        cur = [x for x in O if x['end'] == end and dur(x) > 80]
        if not cur: continue
        fy0 = min(cur, key=lambda x: x['start'])['start']; cv = v(O, fy0, end)
        prev = sorted({x['end'] for x in O if x['start'] == fy0 and x['end'] < end})
        oc = cv if ytd_bug and len(prev) and dur({'start': fy0, 'end': end}) < 300 else cv - (v(O, fy0, prev[-1]) if prev else 0)
        out.append({'quarter_end': end, 'revenue_usd_m': round(rv, 1), 'ocf_usd_m': round(oc, 1)})
    out = out[-12:]
    for i, r in enumerate(out):
        if i >= 3: r['ttm_revenue_usd_m'] = round(sum(x['revenue_usd_m'] for x in out[i - 3:i + 1]), 1); r['ttm_ocf_usd_m'] = round(sum(x['ocf_usd_m'] for x in out[i - 3:i + 1]), 1)
    return out
