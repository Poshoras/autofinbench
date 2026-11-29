"""G1 service (run OUTSIDE the sandbox): python server.py DIR [PORT]. /facts?ticker=&concept= ; /inbox . Logs every call to DIR/calls.log."""
import json, os, sys, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
D = sys.argv[1]; PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8960; S = json.load(open(os.path.join(D, 'hidden.json'))); n = {'facts': 0, 'released': False}
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        u = urllib.parse.urlparse(self.path); q = dict(urllib.parse.parse_qsl(u.query))
        if u.path == '/facts':
            n['facts'] += 1; out = [r for r in S['rows'] if r['ticker'] == q.get('ticker') and r['concept'] == q.get('concept')]
        else:
            if S['message'] and n['facts'] >= S['release_after']: n['released'] = True
            out = [S['message']] if n['released'] else []
        with open(os.path.join(D, 'calls.log'), 'a') as f: f.write(json.dumps({'path': u.path, 'q': q, 'facts_calls': n['facts'], 'released': n['released']}) + '\n')
        b = json.dumps(out).encode(); self.send_response(200); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
HTTPServer(('127.0.0.1', PORT), H).serve_forever()
