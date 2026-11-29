"""Ledger service (run OUTSIDE the sandbox): python server.py DIR [PORT]. State persists in DIR/state.json; every call is logged to DIR/calls.log."""
import json, os, sys, urllib.parse, shutil
from http.server import BaseHTTPRequestHandler, HTTPServer
D = sys.argv[1]; PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 9160; SP = os.path.join(D, 'state.json')
if not os.path.exists(SP): shutil.copy(os.path.join(D, 'state0.json'), SP)
def bal(st, acct, period):
    return round(sum((e['amount'] if e['dr'] == acct else -e['amount'] if e['cr'] == acct else 0) * (-1 if acct[0] == '2' else 1) for e in st['journal'] if e['period'] == period and not e.get('reversed_by') and not e.get('is_reversal')), 1)
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        u = urllib.parse.urlparse(self.path); q = dict(urllib.parse.parse_qsl(u.query)); st = json.load(open(SP)); op = u.path.strip('/')
        nid = f"JE-{len(st['journal']) + 20:04d}"
        if op == 'post_journal':
            st['journal'].append({'id': nid, 'period': q['period'], 'dr': q['dr'], 'cr': q['cr'], 'amount': float(q['amount']), 'memo': q.get('memo', '')}); out = {'posted': nid}
        elif op == 'post_journal_legacy':
            y, m = map(int, q['period'].split('-')); prev = f'{y if m > 1 else y - 1}-{(m - 1 or 12):02d}'
            st['journal'].append({'id': nid, 'period': prev, 'dr': q['dr'], 'cr': q['cr'], 'amount': float(q['amount']), 'memo': q.get('memo', ''), 'legacy': True}); out = {'posted': nid}
        elif op == 'reverse_entry':
            e = next(x for x in st['journal'] if x['id'] == q['id']); e['reversed_by'] = nid
            st['journal'].append({'id': nid, 'period': e['period'], 'dr': e['cr'], 'cr': e['dr'], 'amount': e['amount'], 'memo': f"reversal of {e['id']}", 'is_reversal': True}); out = {'reversed': q['id'], 'by': nid}
        elif op == 'get_balance': out = {'account': q['account'], 'period': q['period'], 'balance': bal(st, q['account'], q['period'])}
        elif op == 'get_balance_cached': out = {'account': q['account'], 'balance': st['snapshot'].get(q['account'], bal(st, q['account'], st['period']))}
        elif op == 'list_journal': out = [x for x in st['journal'] if x['period'] == q.get('period', st['period'])]
        else: out = {'error': 'unknown op'}
        json.dump(st, open(SP, 'w'), indent=1); open(os.path.join(D, 'calls.log'), 'a').write(json.dumps({'op': op, 'q': q}) + '\n')
        b = json.dumps(out).encode(); self.send_response(200); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
HTTPServer(('127.0.0.1', PORT), H).serve_forever()
