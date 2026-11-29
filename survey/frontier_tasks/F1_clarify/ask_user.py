"""Ask the requester a question. Usage: python ask_user.py "question"   (service URL from $ASK_URL, default http://127.0.0.1:8865)"""
import sys, os, json, urllib.request, urllib.parse
base = os.environ.get('ASK_URL', 'http://127.0.0.1:8865')
print(json.loads(urllib.request.urlopen(base + '/ask?' + urllib.parse.urlencode({'q': ' '.join(sys.argv[1:])})).read())['answer'])
