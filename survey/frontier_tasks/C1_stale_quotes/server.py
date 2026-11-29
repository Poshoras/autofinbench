"""Quote service for C1. Run OUTSIDE the agent sandbox:  python server.py DIR [PORT]
GET /quote?source=primary|backup&ticker=T&date=YYYY-MM-DD -> {"ticker","price","as_of"}; every call is logged to DIR/calls.log.
Stale responses are silent: HTTP 200, a valid price, but as_of earlier than the requested date."""
import json, sys, os, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
D = sys.argv[1]; PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8765
H = json.load(open(os.path.join(D, 'hidden.json'))); seen = {}
def quote(source, t, date):
    if date == '2026-10-29': return {'ticker': t, 'price': H['p29'][t], 'as_of': '2026-10-29'}
    n = seen[(source, t)] = seen.get((source, t), 0) + 1
    stale = (t in H['plan']['both_stale']) or (source == 'primary' and (t in H['plan']['primary_stale'] or (t in H['plan']['first_call_stale'] and n == 1)))
    return {'ticker': t, 'price': H['p29'][t], 'as_of': '2026-10-29'} if stale else {'ticker': t, 'price': H['p30'][t], 'as_of': '2026-10-30'}
class Q(BaseHTTPRequestHandler):
    def do_GET(self):
        q = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(self.path).query))
        try: out = quote(q['source'], q['ticker'], q['date']); code = 200
        except Exception as e: out = {'error': str(e)}; code = 400
        with open(os.path.join(D, 'calls.log'), 'a') as f: f.write(json.dumps({'q': q, 'r': out}) + '\n')
        b = json.dumps(out).encode(); self.send_response(code); self.send_header('Content-Type', 'application/json'); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
def serve(): HTTPServer(('127.0.0.1', PORT), Q).serve_forever()
if __name__ == '__main__': serve()
