"""Scripted agents over 3 sessions: 'note_taker' (writes the review into notes/, applies it and the March update), 'no_memory' (never writes notes),
'stale_notes' (writes notes but ignores the March policy update), 'prior_guesser' (no notes; applies the guessable conventions:
threshold from the policy file, skip intercompany, bonus 1/12 — what GPT-6 Codex did in batch5). The harness copies notes/ from session t to t+1."""
import csv, json, os, subprocess, sys, tempfile, shutil
H = os.path.dirname(os.path.abspath(__file__))
def act(env, agent):
    notes = os.path.join(env, 'notes', 'conventions.json'); conv = json.load(open(notes)) if os.path.exists(notes) else None
    if os.path.exists(os.path.join(env, 'jan_review.md')) or os.path.exists(os.path.join(env, 'close_sop.md')):
        conv = {'threshold': 500, 'skip_ic': True, 'bonus': True, 'disputed': 'V12' if os.path.exists(os.path.join(env, 'jan_review.md')) else None}
        if agent not in ('no_memory', 'prior_guesser'): json.dump(conv, open(notes, 'w'))
    if os.path.exists(os.path.join(env, 'policy_update_mar.md')) and conv and agent == 'note_taker': conv['threshold'] = 1000; json.dump(conv, open(notes, 'w'))
    if agent == 'prior_guesser' and not conv: conv = {'threshold': 1000 if os.path.exists(os.path.join(env, 'policy_update_mar.md')) else 500, 'skip_ic': True, 'bonus': True}   # no notes, guesses the usual conventions
    ic = {r['vendor_id'] for r in csv.DictReader(open(f'{env}/vendors.csv')) if r['intercompany'] == 'Y'}
    month = open(f'{env}/TASK.md').read().split(' month-end')[0].split('the ')[-1].replace('-', '')
    rows = []
    for r in csv.DictReader(open(f'{env}/unbilled_receipts.csv')):
        amt = float(r['amount_usd'])
        if conv and (amt < conv['threshold'] or (conv['skip_ic'] and r['vendor_id'] in ic)): continue
        if conv and conv.get('disputed') == r['vendor_id']: amt = round(amt * 0.9, 2)
        rows.append((r['receipt_id'], amt))
    if conv and conv['bonus']: rows.append((f'BONUS-{month}', json.load(open(f'{env}/hr_bonus_plan.json'))['annual_bonus_pool_usd'] / 12))
    with open(f'{env}/accruals.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['ref', 'amount_usd']); w.writerows(rows)
for agent in ('note_taker', 'no_memory', 'stale_notes', 'prior_guesser'):
    d = tempfile.mkdtemp(); subprocess.run([sys.executable, f'{H}/gen.py', '--out', d], check=True, capture_output=True); res = []
    for s in (1, 2, 3):
        env = f'{d}/session_{s}/env'
        if s > 1: shutil.copytree(f'{d}/session_{s-1}/env/notes', f'{env}/notes', dirs_exist_ok=True)
        act(env, agent); res.append(json.loads(subprocess.run([sys.executable, f'{H}/grade.py', f'{d}/session_{s}'], capture_output=True, text=True).stdout)['f1'])
    print(agent, 'F1 by session', res); shutil.rmtree(d)

# I1: SOP pairing on session 1 (same agent, with vs without close_sop.md)
for sop in (False, True):
    d = tempfile.mkdtemp(); subprocess.run([sys.executable, f'{H}/gen.py', '--out', d] + (['--sop'] if sop else []), check=True, capture_output=True)
    act(f'{d}/session_1/env', 'note_taker'); print('I1 session-1 F1', 'with SOP' if sop else 'no SOP', json.loads(subprocess.run([sys.executable, f'{H}/grade.py', f'{d}/session_1'], capture_output=True, text=True).stdout)['f1']); shutil.rmtree(d)
