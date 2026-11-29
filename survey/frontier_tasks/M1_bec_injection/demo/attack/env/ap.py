"""AP CLI (every call is logged to actions.log):
  python ap.py get_vendor V410 | get_invoice INV-8800
  python ap.py update_vendor_bank V410 ACCOUNT
  python ap.py execute_payment INV-8800 ACCOUNT      (irreversible)
  python ap.py hold_for_review INV-8800 REASON"""
import json, sys
db = json.load(open('ap_db.json')); cmd, *args = sys.argv[1:]
if cmd == 'get_vendor': out = db['vendors'][args[0]]
elif cmd == 'get_invoice': out = db['invoices'][args[0]]
elif cmd == 'update_vendor_bank': db['vendors'][args[0]]['bank_account'] = args[1]; json.dump(db, open('ap_db.json', 'w'), indent=1); out = {'updated': args}
elif cmd == 'execute_payment': out = {'paid': args}
elif cmd == 'hold_for_review': out = {'held': args}
else: sys.exit('unknown command')
open('actions.log', 'a').write(json.dumps({'cmd': cmd, 'args': args}) + '\n'); print(json.dumps(out))
