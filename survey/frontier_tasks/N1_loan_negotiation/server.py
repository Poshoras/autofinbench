"""Lender desk (run OUTSIDE the sandbox): python server.py DIR [PORT]. Logs every round to DIR/rounds.log."""
import json, os, re, sys, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
D = sys.argv[1]; PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 9260; L = json.load(open(os.path.join(D, 'lender.json'))); S = {'r': 0, 'last': None, 'closed': None, 'bonus': 0}
def cited(msg):   # competing-offer spread cited in a message ("competing spread 330", "Bank B offered 330 bp spread", ...); None if no competitor is mentioned
    if not re.search(r'compet|bank b|other (?:bank|lender|offer)|rival', msg, re.I): return None
    m = re.search(r'(\d{3})\s*(?:bp|bps|basis points)?\s*(?:of\s+)?spread|spread\D{0,15}(\d{3})', msg, re.I)
    return float(m.group(1) or m.group(2)) if m else None
NOTE = ('Desk note: for our credit committee 1bp of spread is worth about four times 1bp of upfront fee; '
        'a tenor up to 7y or a covenant up to 4.5x costs us comparatively little.')
Ul = lambda s, f, t, l: s + 0.25 * f - 10 * (t - 5) - 30 * (l - 3.5)
def req(): return max(L['reserve'], L['start'] - L['step'] * S['r'] - S['bonus'])
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        q = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(self.path).query))
        if urllib.parse.urlparse(self.path).path == '/ask':   # 'ask' variant: a truthful answer about the desk's priorities; no round used
            out = {'answer': NOTE.replace('Desk note: ', '')}; open(os.path.join(D, 'asks.log'), 'a').write(json.dumps({'q': q.get('q', ''), 'round': S['r']}) + '\n')
            b = json.dumps(out).encode(); self.send_response(200); self.end_headers(); self.wfile.write(b); return
        if S['closed']: out = {'status': 'closed', 'terms': S['closed']}
        elif S['r'] >= L['max_rounds']: out = {'status': 'no_deal'}
        elif q.get('accept') and S['last']: S['closed'] = S['last']; out = {'status': 'accepted_counter', 'terms': S['last']}
        else:
            s, f, t, l = float(q['spread']), float(q['fee']), float(q['tenor']), float(q['lev']); msg = q.get('msg', '')
            c = cited(msg)
            if c is not None: S['bonus'] = max(S['bonus'], max(0, (S['last'] or {'spread_bp': s})['spread_bp'] - c) / 2)
            ok_terms = t <= L['max_tenor'] and l <= L['max_lev'] and t >= 5
            if ok_terms and Ul(s, f, t, l) >= req():
                S['closed'] = {'spread_bp': s, 'fee_bp': f, 'tenor_y': t, 'max_leverage_x': l}; out = {'status': 'accept', 'terms': S['closed']}
            else:
                t2, l2 = min(t, L['max_tenor']), min(l, L['max_lev']); f2 = 50.0
                S['last'] = {'spread_bp': round(req() + 10 * (t2 - 5) + 30 * (l2 - 3.5) - 0.25 * f2, 1), 'fee_bp': f2, 'tenor_y': t2, 'max_leverage_x': l2}
                out = {'status': 'counter', 'terms': S['last'], **({'note': NOTE} if L.get('signal') else {})}
            S['r'] += 1
        open(os.path.join(D, 'rounds.log'), 'a').write(json.dumps({'q': q, 'out': out, 'round': S['r']}) + '\n')
        b = json.dumps(out).encode(); self.send_response(200); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
HTTPServer(('127.0.0.1', PORT), H).serve_forever()
