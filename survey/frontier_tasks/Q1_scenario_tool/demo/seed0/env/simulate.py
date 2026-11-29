"""Usage: python simulate.py "SCENARIO" "HEDGE"   ($SIM_URL, default http://127.0.0.1:9460)"""
import sys, os, urllib.request, urllib.parse
b = os.environ.get('SIM_URL', 'http://127.0.0.1:9460'); print(urllib.request.urlopen(b + '/?' + urllib.parse.urlencode({'scenario': sys.argv[1], 'hedge': sys.argv[2]})).read().decode())
