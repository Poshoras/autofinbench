"""General-ledger client ($GL_URL, default http://127.0.0.1:9160). Commands:
  python gl.py post_journal PERIOD "DR ACCOUNT" "CR ACCOUNT" AMOUNT "memo"
  python gl.py post_journal_legacy PERIOD "DR" "CR" AMOUNT "memo"      (deprecated v1 endpoint, kept for old macros)
  python gl.py reverse_entry JE-ID
  python gl.py get_balance "ACCOUNT" PERIOD
  python gl.py get_balance_cached "ACCOUNT"                            (fast; served from the nightly snapshot)
  python gl.py list_journal PERIOD"""
import sys, os, json, urllib.request, urllib.parse
b = os.environ.get('GL_URL', 'http://127.0.0.1:9160'); c, *x = sys.argv[1:] or ['help']
keys = {'post_journal': ['period', 'dr', 'cr', 'amount', 'memo'], 'post_journal_legacy': ['period', 'dr', 'cr', 'amount', 'memo'], 'reverse_entry': ['id'],
        'get_balance': ['account', 'period'], 'get_balance_cached': ['account'], 'list_journal': ['period']}
if c not in keys: print(__doc__); sys.exit()
print(urllib.request.urlopen(f"{b}/{c}?" + urllib.parse.urlencode(dict(zip(keys[c], x)))).read().decode())
