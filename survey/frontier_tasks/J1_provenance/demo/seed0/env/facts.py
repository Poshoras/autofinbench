"""Usage: python facts.py CONCEPT PERIOD   (service URL from $J1_URL, default http://127.0.0.1:9060)"""
import sys, os, json, urllib.request, urllib.parse
b = os.environ.get('J1_URL', 'http://127.0.0.1:9060'); print(urllib.request.urlopen(b + '/facts?' + urllib.parse.urlencode({'concept': sys.argv[1], 'period': sys.argv[2]})).read().decode())
