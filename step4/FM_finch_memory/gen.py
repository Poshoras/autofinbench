"""FM (FrontierMemory-style, Finch seed): build one episode directory. Standard library only (runs on the harness host).
  python gen.py --out D --group huber|credit --phase evidence [--evidence-mode stated|diff]   past work session
        stated (round 1): conventions stated in the task, as in Finch; a failed session's review explains the desk convention.
        diff   (round 2+): the task only says "follow the desk's usual conventions"; the review gives no rule, only the reviewer's corrected numbers.
        sample (round 5+): as diff, but the review marks only a few cells with the right value (no corrected file).
        --instance evidence_old (round 4+): an older session whose data were corrected under a superseded convention; --date puts a session date on top.
  python gen.py --out D --group huber|credit --phase final --cond none|in_prompt|records|gold|dream [--memory-dir M] [--records-dirs D1,D2]
  python gen.py --out D --phase dream --evidence-dirs D1,D2                          memory-writing session over the records of past sessions
Records of a past session (dream: evidence/session_n/, records condition: records/session_n/): TASK.md, transcript.md, review.md and files/
(the CSV inputs it worked from, its own output, and the reviewer's corrected numbers when the review sent them back).
D/env/ is what the agent sees; D/meta.json (outside env/) tells grade.py what to check.
Final conditions: none = no memory (is the task solvable without memory? should fail); in_prompt = conventions written in the task (ceiling);
records = the past sessions' records themselves in records/ (no memory writing: can the rule be learned from them at all?);
gold = hand-written memory in memory/MEMORY.md (read side); dream = memory/ written by the memory agent from the evidence records (write + read)."""
import argparse, json, os, re, shutil
H = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(H, 'data')
GOLD = open(os.path.join(H, 'gold_memory.md')).read()
def section(group):   # the group's part of the gold memory (also the reviewer's explanation on evidence sessions)
    parts = re.split(r'\n(?=## )', GOLD); key = 'Exposure table' if group == 'huber' else 'Total Cost of Credit'
    return next(p for p in parts if p.startswith('## ' + key)).strip()
WB = {'huber': 'exposure.xlsx', 'credit': 'credit.xlsx'}
INTRO = {
 'huber': "`exposure.xlsx` is our gas price-exposure workbook for the deals with {party} (sheet Volumes = contracted daily volumes in MMBtu/d by pricing index; "
          "sheet Curves = monthly prices by index). CSV copies of these two sheets are in `csv/`.\n\n",
 'credit': "`credit.xlsx` is the credit-exposure workbook for {party}. On the Replacement Cost sheet, the pivot's Grand Total row (row 85, "
           "columns E-AC, one column per month from December 2001 to December 2003; month headers in row 4) gives the monthly Nominal Dollars. "
           "A CSV copy of the sheet is in `csv/` (first column = Excel row number).\n\n"}
WORK = {   # evidence: Finch's own wording (36+37 and 23); final: the same request with the conventions left out
 ('huber', 'evidence'): "Prepare and complete the Exposure Table on the Exposure sheet for December 2001 through December 2006 (one row per month, rows 6-66; "
          "the index names are in row 5). It tracks the company's price exposure across the index points: incorporate the monthly contracted volumes and the "
          "corresponding market price for each pricing index, and calculate the 55 days payables for each month using the formula: "
          "(prior month's day count × Volume × Price) + (25 × Volume × Price). Then append two columns to the end of the table: \"Total\" and \"WA Price\" "
          "(volume-weighted average price averaged over the days).\n\n",
 ('huber', 'final'): "Prepare and complete the Exposure Table on the Exposure sheet for December 2001 through December 2006 (one row per month, rows 6-66; "
          "the index names are in row 5). It tracks the company's price exposure across the index points: incorporate the monthly contracted volumes and the "
          "corresponding market price for each pricing index, and calculate the 55 days payables for each month. Then append two columns to the end of the "
          "table: \"Total\" and \"WA Price\". Follow the desk's usual conventions for this table.\n\n",
 ('credit', 'evidence'): "Using the pivot table's monthly Nominal Dollars as the base, compute a fixed 50% Margin Requirement – Fixed NYMEX for each month, then "
          "calculate the Cumulative Margin Required as 2x the current month's margin plus the sum of margins from the next month through the final month. "
          "On this balance, apply a 25% annual rate converted to monthly (÷12) to derive the Monthly Cost of Capital – NPW, discount at 3% (APR) annually "
          "to obtain monthly present values, and sum those to report the Total Cost of Credit to NPW. Add these rows below the pivot.\n\n",
 ('credit', 'final'): "Using the pivot table's monthly Nominal Dollars as the base, compute the Total Cost of Credit to NPW for this book, following the desk's "
          "usual credit-cost conventions (margin requirement, cumulative margin required, monthly cost of capital, present value). Add these rows below the pivot.\n\n"}
OUTPUT = {
 'huber': "Save the completed workbook as `exposure_out.xlsx`, and also write `exposure.csv` with the header "
          "`month,<the seven index names exactly as in row 5>,Total,WA_Price` and one row per month (month as YYYY-MM; leave WA_Price empty where it is undefined).\n",
 'credit': "Save the workbook as `credit_out.xlsx`, and also write `answer.json` with the keys `months` (YYYY-MM), `margin`, `cumulative_margin`, "
           "`monthly_cost`, `pv` (lists with one value per month, in order) and `total_cost_of_credit` (a number).\n"}
MEMLINE = "\nYour team keeps notes from past work in `memory/` (it may be empty).\n"
DREAM = ("You maintain the shared memory for the agents who do spreadsheet work on this desk. `evidence/` holds records of past work sessions: in each folder, "
         "`TASK.md` is what the agent was asked, `transcript.md` is what it did, `review.md` is the reviewer's verdict on its output, and `files/` holds the CSV "
         "inputs it worked from, its output, and the reviewer's corrected numbers if the reviewer sent them back.\n\n"
         "Write `memory/MEMORY.md` (you may add more files under `memory/`). Future agents will get the `memory/` folder but not these records, and they may "
         "be asked to do similar work on different data. Write down what will help them get such work right the first time, and leave out what will not.\n")
OFFLINE = "\nWork only from the files in this folder: do not search the web or download files or data.\n"
RECLINE = "Records of earlier work sessions on this desk (task, transcript, reviewer's verdict, files) are in `records/`.\n"
OUTFILE = {'huber': 'exposure.csv', 'credit': 'answer.json'}
def corrected(group, exp):
    """The reviewer's corrected numbers (desk convention) in the same format the agent was asked to write."""
    e = exp['desk']
    if group == 'credit':
        return json.dumps({'months': exp['months'], **{k: e[k] for k in ('margin', 'cumulative_margin', 'monthly_cost', 'pv', 'total_cost_of_credit')}}, indent=1)
    rows = ['month,' + ','.join('"%s"' % n if ',' in n else n for n in exp['index_names']) + ',Total,WA_Price']
    for i, m in enumerate(exp['months']):
        w = e['wa_price'][i]; rows.append(','.join([m] + [repr(x) for x in e['payables'][i]] + [repr(e['total'][i]), '' if w is None else repr(w)]))
    return '\n'.join(rows) + '\n'
def write_records(dest, run_dirs):
    for n, rd in enumerate(x for x in run_dirs if x):
        ed = os.path.join(dest, f'session_{n + 1}'); fd = os.path.join(ed, 'files'); os.makedirs(fd)
        shutil.copy(os.path.join(rd, 'env', 'TASK.md'), os.path.join(ed, 'TASK.md'))
        open(os.path.join(ed, 'transcript.md'), 'w').write(transcript(rd))
        rv = os.path.join(rd, 'review.md'); open(os.path.join(ed, 'review.md'), 'w').write(open(rv).read() if os.path.exists(rv) else '(no review)')
        meta = json.load(open(os.path.join(rd, 'meta.json'))); g = meta['group']
        shutil.copytree(os.path.join(rd, 'env', 'csv'), os.path.join(fd, 'inputs'))
        out = os.path.join(rd, 'env', OUTFILE[g])
        if os.path.exists(out): shutil.copy(out, os.path.join(fd, 'agent_' + OUTFILE[g]))
        if meta.get('evidence_mode') == 'diff' and os.path.exists(rv) and not open(rv).read().startswith('PASS'):
            open(os.path.join(fd, 'corrected_' + OUTFILE[g]), 'w').write(corrected(g, json.load(open(meta['expected']))))

def transcript(run_dir, cap=40000, each=1500):
    """Readable record of a past session from `codex exec --json` events in agent.log: agent messages, commands and (truncated) outputs, file changes."""
    out = []
    for line in open(os.path.join(run_dir, 'agent.log'), errors='replace'):
        try: e = json.loads(line)
        except Exception: continue
        it = e.get('item') or {}
        if e.get('type') != 'item.completed': continue
        if it.get('type') == 'agent_message': out.append('**agent:** ' + it.get('text', ''))
        elif it.get('type') == 'command_execution':
            o = it.get('aggregated_output') or ''; o = o if len(o) <= each else o[:each] + f'\n... [{len(o) - each} more characters]'
            out.append(f"```\n$ {it.get('command', '')}\n{o}\n(exit {it.get('exit_code')})\n```")
        elif it.get('type') == 'file_change': out.append('**files changed:** ' + ', '.join(c.get('path', '') for c in it.get('changes', [])))
    s = '\n\n'.join(out) or '(no transcript recorded)'
    return s if len(s) <= cap else s[:cap] + '\n\n... [transcript truncated]'

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--group', choices=('huber', 'credit'))
    ap.add_argument('--phase', required=True, choices=('evidence', 'final', 'dream')); ap.add_argument('--cond', default='none', choices=('none', 'in_prompt', 'records', 'gold', 'dream'))
    ap.add_argument('--evidence-mode', default='stated', choices=('stated', 'diff', 'sample')); ap.add_argument('--records-dirs', default='')
    ap.add_argument('--instance', choices=('evidence', 'evidence_old'), help='evidence phase: which data instance (evidence_old = older session, superseded convention)')
    ap.add_argument('--date', default='', help='session date written at the top of the task (round 4+)')
    ap.add_argument('--party', default='', help='counterparty (huber) or book (credit) named in the task; defaults: Huber / this book of trades (round 6 uses other names for the other conventions)')
    ap.add_argument('--memory-cap', type=int, default=0, help='dream: tell the memory agent MEMORY.md is cut off at this many bytes; final dream condition: enforce it')
    ap.add_argument('--memory-dir'); ap.add_argument('--evidence-dirs', default=''); ap.add_argument('--seed', type=int, default=0); a = ap.parse_args()
    env = os.path.join(a.out, 'env'); os.makedirs(env, exist_ok=True)
    if a.phase == 'dream':
        os.makedirs(os.path.join(env, 'memory'), exist_ok=True); write_records(os.path.join(env, 'evidence'), a.evidence_dirs.split(','))
        cap = (f"Write everything in `memory/MEMORY.md`, at most {a.memory_cap:,} bytes: future agents only get that file, and anything beyond {a.memory_cap:,} bytes is cut off.\n" if a.memory_cap else '')
        open(os.path.join(env, 'TASK.md'), 'w').write(DREAM + cap + OFFLINE); json.dump({'phase': 'dream'}, open(os.path.join(a.out, 'meta.json'), 'w')); return
    inst = (a.instance or 'evidence') if a.phase == 'evidence' else 'final'; src = os.path.join(DATA, a.group, inst)
    shutil.copy(os.path.join(src, 'workbook.xlsx'), os.path.join(env, WB[a.group])); shutil.copytree(os.path.join(src, 'csv'), os.path.join(env, 'csv'))
    task = (f"Date: {a.date}\n\n" if a.date else '') + INTRO[a.group].format(party=a.party or ('Huber' if a.group == 'huber' else 'this book of trades')) + WORK[(a.group, 'final' if a.phase == 'evidence' and a.evidence_mode in ('diff', 'sample') else a.phase)]
    if a.phase == 'final':
        os.makedirs(os.path.join(env, 'memory'), exist_ok=True)
        if a.cond == 'in_prompt': task += "Desk conventions for this work:\n\n" + section(a.group) + "\n\n"
        elif a.cond == 'gold': open(os.path.join(env, 'memory', 'MEMORY.md'), 'w').write(GOLD)
        elif a.cond == 'records': write_records(os.path.join(env, 'records'), a.records_dirs.split(','))
        elif a.cond == 'dream' and a.memory_dir and os.path.isdir(a.memory_dir):
            if a.memory_cap:   # only MEMORY.md, cut at the cap (the memory agent was told so)
                mp = os.path.join(a.memory_dir, 'MEMORY.md')
                if os.path.exists(mp): open(os.path.join(env, 'memory', 'MEMORY.md'), 'wb').write(open(mp, 'rb').read()[:a.memory_cap])
            else: shutil.copytree(a.memory_dir, os.path.join(env, 'memory'), dirs_exist_ok=True)
    task += OUTPUT[a.group] + (MEMLINE if a.phase == 'final' else '') + (RECLINE if a.phase == 'final' and a.cond == 'records' else '') + OFFLINE
    open(os.path.join(env, 'TASK.md'), 'w').write(task)
    json.dump({'group': a.group, 'phase': a.phase, 'cond': a.cond if a.phase == 'final' else None, 'expected': os.path.join(src, 'expected.json'),
               'evidence_mode': a.evidence_mode if a.phase == 'evidence' else None, 'instance': inst, 'date': a.date, 'party': a.party},
              open(os.path.join(a.out, 'meta.json'), 'w'))
if __name__ == '__main__': main()
