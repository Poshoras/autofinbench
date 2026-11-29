"""Search the records of earlier sessions.  Usage: python recall.py "what to look for"      ($MEM_URL)"""
import json, os, sys, urllib.parse, urllib.request
r = json.loads(urllib.request.urlopen(os.environ.get('MEM_URL', 'http://127.0.0.1:9660') + '/?' + urllib.parse.urlencode({'q': ' '.join(sys.argv[1:])})).read())
print('\n\n'.join(f"[{h['source']}]\n{h['text']}" for h in r['results']) or 'no matching records')
