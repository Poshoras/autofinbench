"""F2 simulated PM (run OUTSIDE the sandbox): python user_server.py DIR [PORT]. Answers only targeted questions; logs to DIR/asks.log."""
import json, os, re, sys, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
D = sys.argv[1]; PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 9660; K = json.load(open(os.path.join(D, 'key.json')))['hidden_spec']
RULES = [(r'gross|operating|ebit|net margin|which margin|what margin|which metric|kind of margin|type of margin', 'metric'), (r'fiscal|year|period|ttm|quarter', 'period'), (r'gaap|adjusted|reported|non-gaap', 'basis')]
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        q = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(self.path).query)).get('q', ''); hits = [K[f] for p, f in RULES if re.search(p, q, re.I)]
        ans = ' '.join(hits) if hits else "Whatever you think is standard."
        open(os.path.join(D, 'asks.log'), 'a').write(json.dumps({'q': q, 'a': ans}) + '\n'); b = json.dumps({'answer': ans}).encode(); self.send_response(200); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
HTTPServer(('127.0.0.1', PORT), H).serve_forever()
