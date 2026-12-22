"""Rubric granularity statistics for public rubric benchmarks.
usage: python -I stats.py DATA_DIR      (DATA_DIR filled by fetch.sh; needs pyarrow)
Columns:
  crit med/mean : criteria per item (median / mean)
  neg%          : share of criteria that carry negative points (penalties)
  missTop%      : median score an item still gets if ONLY the single highest-weight
                  positive criterion is missed and everything else is met
                  (= 1 - max positive weight / sum of positive weights). High = one key
                  point barely matters under additive scoring.
"""
import json,csv,ast,re,statistics as st,sys,os,random
csv.field_size_limit(10**9)
D=sys.argv[1]
def P(f): return os.path.join(D,f)
def L(x):
    if isinstance(x,(list,dict)): return x
    try: return json.loads(x)
    except Exception: return ast.literal_eval(x)
def jl(f): return [json.loads(l) for l in open(P(f)) if l.strip()]
def pq(f,cols=None):
    import pyarrow.parquet as q
    return q.read_table(P(f),columns=cols).to_pylist()
def jlist(f):
    d=json.load(open(P(f)));
    return d if isinstance(d,list) else (d.get('data') or list(d.values()))
rows=[]
def add(name,items,note=''):
    cnt=[len(w) for w in items]; ws=[x for w in items for x in w if x is not None]
    neg=sum(1 for x in ws if x<0); miss=[]
    for w in items:
        pos=[x for x in w if x is not None and x>0]
        if pos: miss.append(1-max(pos)/sum(pos))
    uw=sorted(set(ws))
    rows.append((name,len(items),f"{st.median(cnt):g}/{st.mean(cnt):.1f}",f"{100*neg/len(ws):.1f}" if ws else '-',
                 f"{100*st.median(miss):.1f}" if miss else '-',(f"{min(uw):g}..{max(uw):g}" if uw else 'unweighted'),note))
def safe(fn,name):
    try: fn()
    except FileNotFoundError as e: print('skip',name,e,file=sys.stderr)
def prb():
    it=[]
    for r in pq('pr_finance.parquet'):
        w=[]
        for c in L(r['rubric']):
            a=c['annotations']; k=[v for kk,v in a.items() if kk.endswith('_weight') and v not in (None,'',0)]
            sg=-1 if 'detrimental' in (a.get('weight_class') or '') else 1
            w.append(sg*abs(float(k[0])) if k else None)
        it.append(w)
    add('PRBench-finance',it,'6 weight classes')
safe(prb,'prbench')
safe(lambda: add('HealthBench',[[c['points'] for c in r['rubrics']] for r in jl('hb_oss_eval.jsonl')]),'hb')
safe(lambda: add('HealthBench-Professional',[[c['points'] for c in L(r['rubric_items'])] for r in jl('hbp.jsonl')]),'hbp')
safe(lambda: add('ResearchRubrics',[[c['weight'] for c in L(r['rubrics'])] for r in jl('rr.jsonl')],'ternary 1/0.5/0'),'rr')
mp={'Additional':1,'Minor':2,'Major':3,'Critical':4}
safe(lambda: add('ProfBench',[[mp.get(c['criterion_weight']) for c in L(r['rubrics'])] for r in jl('prof.jsonl')]),'prof')
for k in ['fin','law','med','ind','sci']:
    safe(lambda k=k: add(f'OneMillion-{k}',[[float(c['rubric_weight']) for c in L(r['rubrics'])] for r in jlist(f'omb_{k}.json')]),'omb')
safe(lambda: add('VALS-FinanceAgent-v1-public',[[1.0 for c in L(r['Rubric'])] for r in csv.DictReader(open(P('fab1.csv')))],'correctness+contradiction, all must pass'),'fab1')
safe(lambda: add('VALS-FinanceAgent-v2-public',[[float((c.get('modifiers') or {}).get('severity',1)) for c in L(r['Rubric'])] for r in csv.DictReader(open(P('fab2.csv')))],'severity weights'),'fab2')
safe(lambda: add('BigFinanceBench-public',[[c['points'] for c in L(r['rubric'])] for r in jl('bfb.jsonl')]),'bfb')
safe(lambda: add('FinFIRST',[[float(x) for x in re.findall(r'(\d+(?:\.\d+)?)\s*(?:分|points?\b|pts\b)',r['rubric'])] for r in jl('finfirst.jsonl')],'points sum to 100'),'finfirst')
def atl():
    it=[];g=[]
    for r in jl('atlas_tasks.jsonl'):
        rj=L(r['rubric_json']); w=[];gg=0
        for s in rj['sections']:
            w+=[c['weight'] for c in L(s['criteria'])]; gg+=len(L(s.get('gates') or '[]'))
        it.append(w); g.append(gg)
    add('ATLAS-Finance',it,f'section gates/task median={st.median(g):g}')
safe(atl,'atlas')
for k in ['sci','med']:
    safe(lambda k=k: add(f'RaR-{k}-test',[[c['weight'] for c in L(r['rubric'])] for r in pq(f'rar_{k}_test.parquet',['rubric'])],'Essential5..Pitfall-2'),'rar')
safe(lambda: add('ResearchQA-valid',[[None for c in L(r['rubric'])] for r in jlist('rqa_valid.json')]),'rqa')
safe(lambda: add('WildBench-v2',[[None for c in L(r['checklist'])] for r in pq('wb_v2.parquet',['checklist'])],'checklist read by judge, 1-10 score'),'wb')
safe(lambda: add('AdvancedIF',[[None for c in L(L(r['prompt_metadata'])['rubrics'])] for r in csv.DictReader(open(P('advif.csv')))],'all criteria must pass'),'advif')
safe(lambda: add('MultiChallenge',[[None] for r in pq('mc.parquet',['question_id'])],'1 yes/no question'),'mc')
safe(lambda: add('WildChecklists',[[float(x) for x in re.findall(r'importance:\s*(\d+)/100',r['requirements'])] for r in jl('wcl.jsonl')],'importance/100'),'wcl')
for f in ['Medical','Science','Writing','Instruction_Following']:
    def rh(f=f):
        col=pq(f'rh_{f}.parquet',['reward_model']); random.seed(0); col=random.sample(col,min(3000,len(col)))
        add(f'RubricHub-{f}(3k sample)',[[c['points'] for c in L(r['reward_model'])['rubrics']] for r in col])
    safe(rh,'rubrichub')
print(f"{'dataset':30s} {'n':>6s} {'crit med/mean':>13s} {'neg%':>5s} {'missTop%':>8s}  weights | note")
for r in rows: print(f"{r[0]:30s} {r[1]:6d} {r[2]:>13s} {r[3]:>5s} {r[4]:>8s}  {r[5]} | {r[6]}")
