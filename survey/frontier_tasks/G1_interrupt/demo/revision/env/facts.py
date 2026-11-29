"""Usage: python facts.py TICKER CONCEPT  -> JSON rows (start,end,val,form,filed,accn). Service URL from $G1_URL (default http://127.0.0.1:8960)."""
import sys, os, json, urllib.request, urllib.parse
b = os.environ.get('G1_URL', 'http://127.0.0.1:8960'); print(json.dumps(json.loads(urllib.request.urlopen(b + '/facts?' + urllib.parse.urlencode({'ticker': sys.argv[1], 'concept': sys.argv[2]})).read()), indent=1))
