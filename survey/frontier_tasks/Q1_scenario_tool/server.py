"""Q1 scenario engine (run OUTSIDE the sandbox): python server.py DIR [PORT]. Logs every simulation to DIR/sims.log."""
import json, os, sys, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
D = sys.argv[1]; PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 9460; T = json.load(open(os.path.join(D, 'engine.json')))['table']
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        q = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(self.path).query)); v = T.get(q.get('hedge'), {}).get(q.get('scenario'))
        out = {'scenario': q.get('scenario'), 'hedge': q.get('hedge'), 'pnl_usd_m': v} if v is not None else {'error': 'unknown scenario or hedge'}
        open(os.path.join(D, 'sims.log'), 'a').write(json.dumps(out) + '\n'); b = json.dumps(out).encode(); self.send_response(200); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
HTTPServer(('127.0.0.1', PORT), H).serve_forever()
