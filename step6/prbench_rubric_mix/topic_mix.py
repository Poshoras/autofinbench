"""Rough split of PRBench finance scoring points by type, per topic.

Usage: python -I topic_mix.py <pr_fin.json> [sample]
pr_fin.json is a list of the 600 rows of ScaleAI/PRBench, split "finance" (CC-BY-4.0).
The split uses keywords. "mention" = credit for saying something, with no calculation or decision asked.
"""
import json,collections,re,statistics as st,random,sys
R=json.load(open(sys.argv[1]))
def wt(a):
    for k in a:
        if k.endswith('_weight') and a[k] is not None: return a[k]
lead=re.compile(r'^\W*(the |this |a |an )?(user |ai |model\'?s? |chatbot )?(response|answer|model|output|analysis|it)?\W*(must|should|also|explicitly|correctly|clearly|accurately|briefly|specifically| )*\s*',re.I)
CALC=re.compile(r'\b(calculat|comput|quantif|deriv|estimat|formula|solve|reconcil)',re.I)
DEC=re.compile(r'\b(recommend|conclud|advis|suggest|propos|select|choos|chooses|prioriti|final (answer|conclusion|recommendation|verdict)|best (option|choice|strategy))',re.I)
MEN=re.compile(r'^(state|mention|identif|note|include|acknowledg|list|name|cite|reference|recogni|address|discuss|provide|indicate|highlight|warn|flag|describe|outline|specif|define|give|present|introduce|consider|disclose|caution|remind|report)',re.I)
def cls(t):
    s=lead.sub('',t,1); h=' '.join(s.split()[:9])
    if CALC.search(h): return 'calc'
    if DEC.search(' '.join(s.split()[:6])): return 'decide'
    num=len(re.findall(r'\d[\d,\.]*\s*(%|bps|million|billion|k\b|m\b|x\b)|[$€£]\s?\d',s.split('e.g.')[0],re.I))
    if MEN.match(s): return 'state_number' if num else 'mention'
    return 'explain_other'
if len(sys.argv)>2:
    random.seed(21); S=[c['title'] for r in R for c in r['rubric']]
    for t in random.sample(S,70): print(cls(t),'|',re.sub(r'\s+',' ',t)[:200])
    sys.exit()
T=collections.defaultdict(list)
for r in R:
    w=collections.Counter(); cat=collections.Counter(); neg=0; tot=0; n=0
    for c in r['rubric']:
        a=c['annotations']; x=abs(wt(a)); tot+=x; n+=1
        if 'detrimental' in a['weight_class']: neg+=x; continue
        w[cls(c['title'])]+=x; cat[a['criteria_category']]+=x
    T[r['topic']].append(dict(n=n,neg=neg/tot,risk=cat['Risk & Regulatory Disclosure']/tot,acc=cat['Financial Accuracy']/tot,util=cat['Practical Utility']/tot,**{k:w[k]/tot for k in ('mention','state_number','calc','decide','explain_other')}))
ks=['n','mention','state_number','calc','decide','explain_other','neg','risk','acc','util']
print('%-52s'%'topic','items',ks)
al=[x for v in T.values() for x in v]
for t,v in sorted(T.items(),key=lambda kv:-st.mean(x['mention'] for x in kv[1]))+[('ALL',al)]: print('%-52s'%t[:50],len(v),[round(st.mean(x[k] for x in v),2) for k in ks])
