"""A2 data service (run OUTSIDE the sandbox): python server.py DIR [PORT]. Enforces the request budget; logs to DIR/calls.log."""
import json, os, sys, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
D = sys.argv[1]; PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 9360; S = json.load(open(os.path.join(D, 'hidden.json'))); n = [0]
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        q = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(self.path).query)); n[0] += 1
        if n[0] > S['budget']: out = {'error': 'request budget exhausted'}
        else: out = {k: S['facts'].get(q['company'], {}).get(k) for k in q['keys'].split(',')}
        open(os.path.join(D, 'calls.log'), 'a').write(json.dumps({'n': n[0], 'q': q, 'out': out}) + '\n')
        b = json.dumps(out).encode(); self.send_response(200); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
HTTPServer(('127.0.0.1', PORT), H).serve_forever()
