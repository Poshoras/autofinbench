"""Usage: python data.py "COMPANY" METRIC|PERIOD [METRIC|PERIOD ...]   ($A2_URL, default http://127.0.0.1:9360). Each invocation uses one request."""
import sys, os, urllib.request, urllib.parse
b = os.environ.get('A2_URL', 'http://127.0.0.1:9360'); print(urllib.request.urlopen(b + '/?' + urllib.parse.urlencode({'company': sys.argv[1], 'keys': ','.join(sys.argv[2:])})).read().decode())
