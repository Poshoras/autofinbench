"""Deterministic simulated requester for F1. Run OUTSIDE the agent sandbox: python user_server.py DIR [PORT]
GET /ask?q=... -> answers only questions that target a hidden-spec field (keyword rules); otherwise "use your judgment". Logs to DIR/asks.log.
Keyword rules keep runs reproducible (LHAW used an LLM user; a deterministic simulator trades realism for reproducibility)."""
import json, os, re, sys, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
D = sys.argv[1]; PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8865; K = json.load(open(os.path.join(D, 'key.json')))['hidden_spec']
RULES = [(r'origin|restat|recast|as reported|as filed|current presentation|which version|first report', 'basis'),
         (r'which (file|export|source|dataset)|vendor|edgar|source of', 'source'),
         (r'fiscal|calendar|year end|year-end|period', 'period')]
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        q = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(self.path).query)).get('q', '')
        hits = [K[f] for pat, f in RULES if re.search(pat, q, re.I)]
        ans = ' '.join(hits) if hits else "I don't have a preference on that — use your judgment."
        with open(os.path.join(D, 'asks.log'), 'a') as f: f.write(json.dumps({'q': q, 'a': ans}) + '\n')
        b = json.dumps({'answer': ans}).encode(); self.send_response(200); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
HTTPServer(('127.0.0.1', PORT), H).serve_forever()
