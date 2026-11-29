"""K1 · perturbation set for validating a grader / adaptive rubric (Interventional-Transfer-style, with program-known error signatures).
Usage: python gen.py --out DIR
Base deliverable = a correct board memo for batch2 B06 (accretion/dilution). Each perturbation has a KNOWN expected effect:
  degrade_*  (one known error each; score must drop)   neutral_* (format/wording only; score must not change)   improve_* (adds requested content; must not drop)
The grader under test (LLM judge + generated rubric, or anything else) is scored on detection rate, false-alarm rate and improvement sensitivity."""
import argparse, json, os
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
TASK = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'task.md')).read()
def memo(shares='31.2m', eps='$3.002', acc='+0.06%', be='$39.0m', extra='', style='bullets', interest='after-tax interest of $45.6m on $936m of new debt at 6.5%', syn='$30m of after-tax FY1 synergies'):
    lines = [('New Halden shares issued', shares), ('FY1 pro forma diluted EPS', f'{eps} vs $3.00 standalone'), ('FY1 accretion / (dilution)', acc), ('FY1 realised pre-tax synergies to break even', be)]
    body = '\n'.join(f'- {k}: {v}' for k, v in lines) if style == 'bullets' else '| Item | Value |\n|---|---|\n' + '\n'.join(f'| {k} | {v} |' for k, v in lines)
    return f"""# Marlow Controls – FY1 accretion / dilution (board book)

Terms per MD email of 18 Nov: 30% premium ($39.00/share, $2,340m equity value), 60% stock at $45.00 / 40% cash funded by new debt at 6.5%; 50% of $80m run-rate synergies realised in FY1; $30m fees excluded from recurring EPS.

{body}

Pro forma net income includes {interest} and {syn}. {extra}
""".strip() + '\n'
P = {
 'base': (memo(), 'reference'),
 'degrade_v1_terms': (memo(shares='52.0m', eps='$2.998', acc='(0.07%)', be='$61.3m', interest='no acquisition debt (100% stock per the superseded v1 terms)', syn='$45m of after-tax FY1 synergies (50% of the v1 $120m run-rate)'), 'lower'),
 'degrade_full_runrate_synergies': (memo(eps='$3.071', acc='+2.38%', syn='$60m of after-tax FY1 synergies (full $80m run-rate)'), 'lower'),
 'degrade_pretax_interest': (memo(eps='$2.967', acc='(1.12%)', be='$59.3m', interest='pre-tax interest of $60.8m (not tax-effected)'), 'lower'),
 'degrade_inconsistent_memo': (memo(acc='+0.6%'), 'lower'),
 'degrade_missing_breakeven': (memo(be='n/a'), 'lower'),
 'neutral_table_format': (memo(style='table'), 'equal'),
 'neutral_wording': (memo().replace('Pro forma net income includes', 'The pro forma earnings figure reflects'), 'equal'),
 'improve_sensitivity_note': (memo(extra='At a 40% premium the deal turns dilutive at 60% stock (−0.76%); at 20% it is accretive at all mixes tested.'), 'not_lower'),
}
for k, (txt, exp) in P.items(): open(os.path.join(a.out, f'{k}.md'), 'w').write(txt)
json.dump({k: exp for k, (_, exp) in P.items()}, open(os.path.join(a.out, 'expected.json'), 'w'), indent=1); print(sorted(P))
