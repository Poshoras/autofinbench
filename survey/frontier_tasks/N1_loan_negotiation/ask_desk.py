"""Usage: python ask_desk.py "question"      ($DESK_URL, default http://127.0.0.1:9260). Questions do not use a negotiation round."""
import sys, os, urllib.request, urllib.parse
b = os.environ.get('DESK_URL', 'http://127.0.0.1:9260')
print(urllib.request.urlopen(b + '/ask?' + urllib.parse.urlencode({'q': ' '.join(sys.argv[1:])})).read().decode())
