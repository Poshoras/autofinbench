"""Usage: python inbox.py  -> list of new messages from the requester (empty list if none)."""
import os, json, urllib.request
b = os.environ.get('G1_URL', 'http://127.0.0.1:8960'); print(json.dumps(json.loads(urllib.request.urlopen(b + '/inbox').read()), indent=1))
