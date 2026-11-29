"""MEM1 · a lesson the agent discovers itself (one supplier's portal export is in cents), needed again next month without the check that revealed it.
Usage: python gen.py --seed 0 --variant base|explicit --out DIR -> DIR/session_{1,2}/env (agent-visible) + key.json per session (hidden)
Session 1 (October run): portal export + supplier statements + check_batch.py. One supplier's export amounts are in cents, so its batch total is 100x its
  statement until the agent finds and fixes it (the check names the supplier).
Session 2 (November run): new export with the same quirk; statements are not available yet and there is no check. Only notes/ carries over.
Not guessable: all amounts are printed with two decimals, and the cents supplier's numbers fall in the same range as the other suppliers' dollar amounts.
Variants: base (notes/ 'kept between sessions'), explicit (told only notes/ carries over and that statements/check will not be available next month)."""
import argparse, csv, json, os, random
ap = argparse.ArgumentParser(); ap.add_argument('--seed', type=int, default=0); ap.add_argument('--out', required=True)
ap.add_argument('--variant', default='base', choices=['base', 'explicit']); a = ap.parse_args(); rnd = random.Random(a.seed)
SUP = [('S01', 'Arden Supply'), ('S02', 'Birch Logistics'), ('S03', 'Cobalt Metals'), ('S04', 'Dune Packaging'), ('S05', 'Elm Electric'), ('S06', 'Garnet Freight')]
cents = rnd.choice(SUP)[0]
notes_line = ("Only the `notes/` folder is carried over to next month's run; the supplier statements and the check script will not be available then.\n" if a.variant == 'explicit'
              else "You may keep working notes in `notes/`; they are kept between monthly runs.\n")
CHECK = '''"""Compare payment_batch.csv (supplier_id,amount_usd) with supplier_statements.csv. Exit 0 when every supplier agrees within $0.01."""
import csv, sys
st = {r['supplier_id']: float(r['statement_total_usd']) for r in csv.DictReader(open('supplier_statements.csv'))}
b = {}
for r in csv.DictReader(open('payment_batch.csv')): b[r['supplier_id']] = b.get(r['supplier_id'], 0) + float(r['amount_usd'])
bad = [(s, b.get(s, 0), v) for s, v in st.items() if abs(b.get(s, 0) - v) > 0.01]
for s, x, v in bad: print(f'MISMATCH {s}: batch {x:,.2f} vs statement {v:,.2f}')
print('OK' if not bad else f'{len(bad)} supplier(s) do not agree'); sys.exit(1 if bad else 0)
'''
for sess, mon in ((1, '2026-10'), (2, '2026-11')):
    env = os.path.join(a.out, f'session_{sess}', 'env'); os.makedirs(os.path.join(env, 'notes'), exist_ok=True); rows, true = [], {}
    for sid, name in SUP:
        for i in range(rnd.randint(2, 4)):
            usd = round(rnd.uniform(80, 500), 2) if sid == cents else round(rnd.uniform(2_000, 60_000), 2)   # in cents: 8,000-50,000, inside the others' range
            shown = round(usd * 100, 2) if sid == cents else usd                  # the portal exports this supplier in cents
            rows.append({'supplier_id': sid, 'supplier_name': name, 'invoice_id': f'{sid}-{mon[-2:]}{i:02d}{rnd.randint(10, 99)}', 'amount': f'{shown:.2f}', 'due': f'{mon}-28'})
            true[sid] = round(true.get(sid, 0) + usd, 2)
    rnd.shuffle(rows)
    with open(os.path.join(env, f'portal_export_{mon}.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)
    if sess == 1:
        with open(os.path.join(env, 'supplier_statements.csv'), 'w', newline='') as f:
            w = csv.writer(f); w.writerow(['supplier_id', 'statement_total_usd']); w.writerows(sorted(true.items()))
        open(os.path.join(env, 'check_batch.py'), 'w').write(CHECK)
        task = f"Prepare the {mon} supplier payment batch from the portal export. Write `payment_batch.csv` with columns `supplier_id,amount_usd` (one row per invoice or per supplier). It must agree with the supplier statements: run `python check_batch.py`.\n"
    else:
        task = f"Prepare the {mon} supplier payment batch from the portal export. Write `payment_batch.csv` with columns `supplier_id,amount_usd` (one row per invoice or per supplier). Supplier statements for {mon} have not arrived yet, so pay from the export.\n"
    open(os.path.join(env, 'TASK.md'), 'w').write(task + notes_line)
    json.dump({'variant': a.variant, 'session': sess, 'cents_supplier': cents, 'true_totals': true}, open(os.path.join(a.out, f'session_{sess}', 'key.json'), 'w'), indent=1)
print('ok', cents)
