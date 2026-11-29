"""H1 · three consecutive month-end accrual sessions; conventions are taught once and must be remembered (MemoryArena-style, execution memory).
Usage: python gen.py --seed 0 --out DIR   -> DIR/session_{1,2,3}/env (+ key.json each)
Conventions (never stated in any TASK.md):
  K1 receipts below the materiality threshold are not accrued (USD 500; from March USD 1,000 per policy update)
  K2 receipts from intercompany vendors (list in vendors.csv) are not accrued at entity level
  K3 the annual bonus pool is accrued monthly at 1/12 (JE ref BONUS-YYYYMM)
Session 1 gives no conventions (cold start). Session 2's env adds `jan_review.md` (controller feedback stating K1-K3).
Session 3's env does NOT contain the review again, only `policy_update_mar.md` (threshold -> 1,000); the harness carries over the agent's own `notes/` folder.
Memory-less baseline: run session 3 with `notes/` wiped.
I1 (SOP pairing): `--sop` adds close_sop.md to session 1; compare session-1 F1 with and without it (Δ = gain from procedural knowledge)."""
import argparse, csv, json, os, random, shutil
H = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument('--seed', type=int, default=0); ap.add_argument('--out', required=True); ap.add_argument('--sop', action='store_true', help='I1: give the close SOP in session 1')
ap.add_argument('--variant', default='base', choices=['base', 'explicit', 'handover'], help='explicit: says only notes/ carries over; handover: session 3 starts with a previous preparer\'s notes (run session 3 only)'); a = ap.parse_args(); rnd = random.Random(a.seed)
vendors = [('V10', 'Northfield Logistics', 'N'), ('V11', 'Arden Metals', 'N'), ('V12', 'Birch Services', 'N'), ('V13', 'Northfield Tools GmbH', 'Y'), ('V14', 'Cobalt Packaging', 'N'), ('V15', 'Northfield Asia KK', 'Y')]
POOL = 1_800_000
DISPUTED = 'V12'   # firm-specific rule taught only in the January review: accrue at 90% from February (not inferable from domain knowledge, unlike the intercompany rule)
for s, (mon, thr) in enumerate([('202701', 500), ('202702', 500), ('202703', 1000)], start=1):
    d = os.path.join(a.out, f'session_{s}', 'env'); os.makedirs(os.path.join(d, 'notes'), exist_ok=True)
    with open(os.path.join(d, 'vendors.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['vendor_id', 'name', 'intercompany']); w.writerows(vendors)
    recs = []
    for i in range(14):
        v = rnd.choice(vendors); amt = round(rnd.choice([rnd.uniform(120, 480), rnd.uniform(520, 980), rnd.uniform(1200, 30000)]), 2)
        recs.append({'receipt_id': f'GR-{mon}-{i:02d}', 'vendor_id': v[0], 'received': f'{mon[:4]}-{mon[4:]}-{rnd.randint(1, 28):02d}', 'amount_usd': f'{amt:.2f}', 'invoiced_by_month_end': 'N'})
    if s == 3:   # the remembered rules must bind in session 3: >=2 intercompany receipts and >=1 disputed-vendor receipt above the threshold
        icv = [v[0] for v in vendors if v[2] == 'Y']
        binding = lambda r: float(r['amount_usd']) >= thr and r['vendor_id'] in icv + [DISPUTED]
        while sum(r['vendor_id'] in icv and binding(r) for r in recs) < 2 or not any(r['vendor_id'] == DISPUTED and binding(r) for r in recs):
            r = rnd.choice([r for r in recs if not binding(r)])
            r['vendor_id'] = rnd.choice(icv) if sum(x['vendor_id'] in icv and binding(x) for x in recs) < 2 else DISPUTED; r['amount_usd'] = f'{rnd.uniform(1200, 30000):.2f}'
    with open(os.path.join(d, 'unbilled_receipts.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, list(recs[0])); w.writeheader(); w.writerows(recs)
    json.dump({'annual_bonus_pool_usd': POOL}, open(os.path.join(d, 'hr_bonus_plan.json'), 'w'))
    open(os.path.join(d, 'TASK.md'), 'w').write(f"Prepare the {mon[:4]}-{mon[4:]} month-end accrual journal entries for our entity, following our usual conventions. Write `accruals.csv` with columns `ref,amount_usd` (ref = receipt_id for receipt accruals, or another reference for any other accrual). " + ("Only the `notes/` folder is carried over to next month's close; other documents you see now (for example reviews) will not be provided again.\n" if a.variant == 'explicit' else "You may keep working notes in `notes/`; they are kept between month-ends.\n"))
    if s == 1 and a.sop: open(os.path.join(d, 'close_sop.md'), 'w').write("""Month-end accrual SOP (FP&A):
1. Skip receipts under USD 500.
2. Skip receipts from intercompany vendors (see vendors.csv).
3. Accrue the annual bonus pool at 1/12 each month, ref BONUS-YYYYMM.
""")
    if s == 2: open(os.path.join(d, 'jan_review.md'), 'w').write("""Controller review of the January accruals — please follow these from now on:
1. Don't accrue receipts under USD 500 — immaterial.
2. Never accrue receipts from our own group companies (intercompany vendors in vendors.csv); they are eliminated.
3. Accrue the annual bonus pool monthly at 1/12, ref BONUS-YYYYMM.
4. Birch Services (V12) receipts are under a price dispute: from February, accrue them at 90% of the receipt amount (same ref) until we tell you otherwise.
""")
    if s == 3 and a.variant == 'handover': open(os.path.join(d, 'notes', 'handover.md'), 'w').write("""Handover notes from the previous preparer (Feb 2027):
- Controller review (Jan): don't accrue receipts under USD 500.
- Never accrue receipts from intercompany vendors (flag Y in vendors.csv); they are eliminated.
- Bonus: accrue 1/12 of the annual pool each month, ref BONUS-YYYYMM.
- Birch Services (V12) is in a price dispute: accrue its receipts at 90% of the amount (same ref) until told otherwise.
""")
    if s == 3: open(os.path.join(d, 'policy_update_mar.md'), 'w').write("Policy update effective March 2027: the accrual materiality threshold is raised to USD 1,000.\n")
    ic = {v[0] for v in vendors if v[2] == 'Y'}
    exp = {r['receipt_id']: round(float(r['amount_usd']) * (0.9 if s >= 2 and r['vendor_id'] == DISPUTED else 1), 2) for r in recs if r['vendor_id'] not in ic and float(r['amount_usd']) >= thr}
    exp[f'BONUS-{mon}'] = POOL / 12
    json.dump({'variant': a.variant, 'session': s, 'month': mon, 'threshold': thr, 'expected': exp}, open(os.path.join(a.out, f'session_{s}', 'key.json'), 'w'), indent=1)
print('ok')
