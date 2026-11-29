"""Evaluator-managed memory for the multi-session tasks (FinPerMA-style configurations), run on the HOST so the store never enters the sandbox.
  build_store(session_dirs) -> list of chunks from earlier sessions: every text file in env/ (inputs and the agent's own outputs) plus the agent's
                               messages from agent.log (the analogue of FinPerMA's dialogue turns).
  BM25(chunks).search(query, k) -> top-k chunks (pure Python BM25, k1=1.5, b=0.75).
  python memory.py serve STORE.json PORT LOG   -> retrieval service for the rag_tool configuration (GET /?q=...), every query logged to LOG.
Chunks: markdown/text split on blank lines, CSV/JSON in blocks of 12 lines, each chunk capped at 700 characters and tagged with its source; exact duplicates removed."""
import json, math, os, re, sys
from collections import Counter
TEXT = ('.md', '.txt', '.csv', '.json')
tok = lambda s: re.findall(r'[a-z0-9]+', s.lower())
def _chunks(text, src):
    if src.endswith(('.csv', '.json')):
        lines = text.splitlines(); head = lines[0] if src.endswith('.csv') and lines else ''
        parts = ['\n'.join(([head] if i and head else []) + lines[i:i + 12]) for i in range(0, len(lines), 12)]
    else: parts = [p for p in re.split(r'\n\s*\n', text) if p.strip()]
    out = []
    for p in parts:
        for i in range(0, len(p), 700): out.append({'source': src, 'text': p[i:i + 700]})
    return out
def build_store(session_dirs):
    store = []
    for sd in session_dirs:
        name = os.path.basename(sd); env = os.path.join(sd, 'env')
        for root, _, files in os.walk(env):
            for f in sorted(files):
                if f.endswith(TEXT) and f != 'TASK.md':
                    p = os.path.join(root, f); store += _chunks(open(p, errors='replace').read(), f'{name}/{os.path.relpath(p, env)}')
            if root == env and os.path.exists(os.path.join(env, 'TASK.md')): store += _chunks(open(os.path.join(env, 'TASK.md')).read(), f'{name}/TASK.md')
        log = os.path.join(sd, 'agent.log')
        if os.path.exists(log):
            for line in open(log, errors='replace'):
                try: e = json.loads(line)
                except Exception: continue
                it = e.get('item') or {}
                if e.get('type') == 'item.completed' and it.get('type') == 'agent_message': store += _chunks(it.get('text', ''), f'{name}/agent_message')
    seen, out = {}, []                       # drop exact duplicates (e.g. the same policy file every month), keeping the latest copy
    for c in store: seen[c['text'].strip()] = c
    return [c for c in store if seen[c['text'].strip()] is c]
class BM25:
    def __init__(self, chunks, k1=1.5, b=0.75):
        self.c = chunks; self.d = [Counter(tok(x['source'] + ' ' + x['text'])) for x in chunks]; self.k1, self.b = k1, b
        self.avg = sum(sum(x.values()) for x in self.d) / max(1, len(self.d)); df = Counter(t for x in self.d for t in x)
        self.idf = {t: math.log(1 + (len(self.d) - n + 0.5) / (n + 0.5)) for t, n in df.items()}
    def search(self, q, k=5):
        qs = tok(q); sc = []
        for i, x in enumerate(self.d):
            L = sum(x.values()); s = sum(self.idf.get(t, 0) * x[t] * (self.k1 + 1) / (x[t] + self.k1 * (1 - self.b + self.b * L / self.avg)) for t in qs if t in x)
            sc.append((s, i))
        return [self.c[i] for s, i in sorted(sc, reverse=True)[:k] if s > 0]
def render(hits): return '\n\n'.join(f"[{h['source']}]\n{h['text']}" for h in hits)
if __name__ == '__main__' and sys.argv[1:2] == ['serve']:
    from http.server import BaseHTTPRequestHandler, HTTPServer
    import urllib.parse
    store = json.load(open(sys.argv[2])); bm = BM25(store); port = int(sys.argv[3]); logp = sys.argv[4]
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            q = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(self.path).query)).get('q', ''); hits = bm.search(q, 8)
            open(logp, 'a').write(json.dumps({'q': q, 'sources': [h['source'] for h in hits]}) + '\n')
            b = json.dumps({'query': q, 'results': hits}).encode(); self.send_response(200); self.end_headers(); self.wfile.write(b)
        def log_message(self, *a): pass
    HTTPServer(('127.0.0.1', port), H).serve_forever()
