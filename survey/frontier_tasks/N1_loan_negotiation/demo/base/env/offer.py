"""Usage: python offer.py SPREAD FEE TENOR LEV ["message"]  |  python offer.py accept      ($DESK_URL, default http://127.0.0.1:9260)"""
import sys, os, urllib.request, urllib.parse
b = os.environ.get('DESK_URL', 'http://127.0.0.1:9260'); a = sys.argv[1:]
q = {'accept': '1'} if a[0] == 'accept' else dict(zip(['spread', 'fee', 'tenor', 'lev', 'msg'], a))
print(urllib.request.urlopen(b + '/?' + urllib.parse.urlencode(q)).read().decode())
