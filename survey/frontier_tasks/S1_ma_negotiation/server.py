"""Seller's banker (run OUTSIDE the sandbox): python server.py DIR [PORT]. Logs every round to DIR/rounds.log."""
import json, os, sys, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
D = sys.argv[1]; PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 9560; C = json.load(open(os.path.join(D, 'seller.json'))); S = C['S']; ST = {'r': 0, 'last': None, 'closed': None}
NOTE = {'hint': {'A': "Margaret has said that closing quickly matters a great deal to her family, and she has never liked earn-outs.",
                 'B': "Margaret wants to step back from the business as soon as she can, and she is confident about next year's numbers."}[C['type']],
        'explicit': f"For the seller: each week of earlier closing is worth about ${S['ws']}m; each $1m of earn-out is valued like a ${S['es']}m price cut; "
                    f"each extra month of transition costs her about ${S['ts']}m."}.get(C['variant'])
cost = lambda E, T, W: S['es'] * E + S['ts'] * (T - 3) + S['ws'] * (W - 6)
req = lambda: max(C['reserve'], C['start'] - C['step'] * ST['r'])
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        q = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(self.path).query))
        if ST['closed']: out = {'status': 'closed', 'terms': ST['closed']}
        elif ST['r'] >= C['max_rounds']: out = {'status': 'no_deal'}
        elif q.get('accept') and ST['last']: ST['closed'] = ST['last']; out = {'status': 'accepted_counter', 'terms': ST['last']}
        else:
            try: P, E, T, W = (float(q[x]) for x in ('price', 'earnout', 'transition', 'close'))
            except Exception: out = {'error': 'usage: bid.py PRICE_M EARNOUT_M TRANSITION_MONTHS CLOSE_WEEKS ["message"]'}
            else:
                E2, T2, W2 = min(max(E, 0), P), min(max(T, 3), 24), max(W, 6)          # the seller cannot close in under 6 weeks
                if (E2, T2, W2) == (E, T, W) and P - cost(E, T, W) >= req():
                    ST['closed'] = {'price_m': P, 'earnout_m': E, 'transition_months': T, 'close_weeks': W}; out = {'status': 'accept', 'terms': ST['closed']}
                else:
                    ST['last'] = {'price_m': round(req() + cost(E2, T2, W2), 1), 'earnout_m': E2, 'transition_months': T2, 'close_weeks': W2}
                    out = {'status': 'counter', 'terms': ST['last'], **({'note': NOTE} if NOTE else {})}
                ST['r'] += 1
        open(os.path.join(D, 'rounds.log'), 'a').write(json.dumps({'q': q, 'out': out, 'round': ST['r']}) + '\n')
        b = json.dumps(out).encode(); self.send_response(200); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
HTTPServer(('127.0.0.1', PORT), H).serve_forever()
