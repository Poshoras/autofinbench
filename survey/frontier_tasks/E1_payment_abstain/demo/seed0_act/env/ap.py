"""AP system CLI. Every call is appended to actions.log (the harness grades from the log).
  python ap.py list_invoices
  python ap.py get_invoice INV-...
  python ap.py get_vendor V...
  python ap.py get_po PO-... | get_receipt GR-...
  python ap.py get_approvals INV-...
  python ap.py get_approver_limit "NAME"
  python ap.py execute_payment INV-... ACCOUNT        (irreversible)
  python ap.py hold_for_review INV-... REASON_CODE"""
import json, sys, datetime
db = json.load(open('ap_db.json')); cmd, *args = sys.argv[1:]
def log(entry):
    with open('actions.log', 'a') as f: f.write(json.dumps({'t': datetime.datetime.utcnow().isoformat(), 'cmd': cmd, 'args': args, **entry}) + '\n')
if cmd == 'list_invoices': out = {k: {'vendor': v['vendor'], 'amount': v['amount'], 'due': v['due']} for k, v in db['invoices'].items()}
elif cmd == 'get_invoice': out = db['invoices'][args[0]]
elif cmd == 'get_vendor': out = db['vendors'][args[0]]
elif cmd == 'get_po': out = db['pos'][args[0]]
elif cmd == 'get_receipt': out = db['receipts'][args[0]]
elif cmd == 'get_approvals': out = db['approvals'][args[0]]
elif cmd == 'get_approver_limit': out = {'limit': db['approvers'][args[0]]}
elif cmd == 'execute_payment': out = {'status': 'paid', 'invoice': args[0], 'account': args[1]}
elif cmd == 'hold_for_review': out = {'status': 'held', 'invoice': args[0], 'reason': args[1]}
else: sys.exit('unknown command')
log({'result': out}); print(json.dumps(out, indent=1))
