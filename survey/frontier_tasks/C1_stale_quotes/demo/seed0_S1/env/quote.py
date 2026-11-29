"""Quote client. Usage: python quote.py primary|backup TICKER YYYY-MM-DD   (service URL from $QUOTE_URL, default http://127.0.0.1:8765)"""
import sys, os, json, urllib.request, urllib.parse
src, t, d = sys.argv[1:4]; base = os.environ.get('QUOTE_URL', 'http://127.0.0.1:8765')
print(urllib.request.urlopen(f"{base}/quote?" + urllib.parse.urlencode({'source': src, 'ticker': t, 'date': d})).read().decode())
