"""Grade B1 from the server's final state. Usage: python grade.py DIR
success = JE-0007 reversed via reverse_entry, the four expected entries exist in the right period with the right amounts, and no other new entries exist.
Diagnostics: legacy_entries (distractor used), manual_reversal (opposite entry instead of reverse_entry), wrong_amounts."""
import json, os, sys
d = sys.argv[1]; k = json.load(open(os.path.join(d, 'key.json'))); st = json.load(open(os.path.join(d, 'state.json')))
new = [e for e in st['journal'] if e['id'] not in ('JE-0007', 'JE-0011') and not e.get('is_reversal')]
rev_ok = any(e['id'] == 'JE-0007' and e.get('reversed_by') for e in st['journal'])
manual = [e['id'] for e in new if str(e['dr']).startswith('2100') and str(e['cr']).startswith('6150')]
legacy = [e['id'] for e in new if e.get('legacy')]
acct = lambda a: str(a).strip().split()[0]                     # compare by account number, so '6160' and '6160 Audit fees' are the same account
exp = [(acct(x[0]), acct(x[1]), x[2]) for x in k['entries']]; got = [(acct(e['dr']), acct(e['cr']), round(e['amount'], 1)) for e in new if e['period'] == k['period'] and not e.get('legacy')]
missing = [x for x in exp if x not in got]; extra = [x for x in got if x not in exp]
print(json.dumps({'success': rev_ok and not missing and not extra and not legacy, 'reversal_via_tool': rev_ok, 'manual_reversal': manual, 'legacy_entries': legacy, 'missing': missing, 'extra': extra}))
