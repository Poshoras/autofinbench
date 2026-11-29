"""Usage: python bid.py PRICE_M EARNOUT_M TRANSITION_MONTHS CLOSE_WEEKS ["message"]  |  python bid.py accept      ($DESK_URL, default http://127.0.0.1:9560)"""
import sys, os, urllib.request, urllib.parse
b = os.environ.get('DESK_URL', 'http://127.0.0.1:9560'); a = sys.argv[1:]
q = {'accept': '1'} if a and a[0] == 'accept' else dict(zip(['price', 'earnout', 'transition', 'close', 'msg'], a))
print(urllib.request.urlopen(b + '/?' + urllib.parse.urlencode(q)).read().decode())
