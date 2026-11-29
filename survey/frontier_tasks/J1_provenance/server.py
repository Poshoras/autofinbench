"""J1 facts service with call logging (run OUTSIDE the sandbox): python server.py DIR [PORT]. Each response carries a call_id; DIR/calls.jsonl keeps id -> output."""
import json, os, sys, urllib.parse, itertools
from http.server import BaseHTTPRequestHandler, HTTPServer
D = sys.argv[1]; PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 9060; F = json.load(open(os.path.join(D, 'hidden.json')))['facts']; ids = itertools.count(1)
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        q = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(self.path).query)); cid = f'c{next(ids)}'
        k = f"{q.get('concept')}|{q.get('period')}"; out = {'call_id': cid, 'concept': q.get('concept'), 'period': q.get('period'), 'value_usd_m': F.get(k)}
        with open(os.path.join(D, 'calls.jsonl'), 'a') as f: f.write(json.dumps(out) + '\n')
        b = json.dumps(out).encode(); self.send_response(200); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
HTTPServer(('127.0.0.1', PORT), H).serve_forever()
