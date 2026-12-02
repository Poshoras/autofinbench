"""What does Conv-FinRe's GT require to be remembered? (numpy only)
Usage: python analyze_gt.py ../conv.jsonl
1) Refit each user's (lambda, gamma) the way the authors do (MNL on standardized mu/var/mdd,
   L2 0.01, bounds [0,20]; grid search) and check it reproduces GT utility_rank.
2) Fit on the first k choices only -> how fast the GT ranking is recoverable (is it one-shot?).
3) Memoryless baselines: utility_rank vs pure momentum (sort by return); user_choice vs 'repeat last'.
"""
import json, re, sys, collections
import numpy as np

rows = [json.loads(l) for l in open(sys.argv[1] if len(sys.argv) > 1 else '../conv.jsonl')]
by = collections.defaultdict(list)
for r in rows: by[r['user_id']].append(r)
pat = re.compile(r"^(\w+): 7d_ret=([-\d.]+)%, vol=([\d.e-]+), mdd=([\d.e-]+), mu=([-\d.e]+), var=([\d.e-]+)", re.M)
def snap(p):
    s = p[p.find('Current market snapshot'):]
    return {m[0]: dict(mu=float(m[4]), var=float(m[5]), mdd=float(m[3])) for m in pat.findall(s)}
def sc(x):
    sd = np.std(x); return x - np.mean(x) if sd < 1e-12 else (x - np.mean(x)) / sd
G = np.linspace(0, 20, 201); LAM, GAM = np.meshgrid(G, G, indexing='ij')
def fit(traj):
    L = 0.01 * (LAM**2 + GAM**2)
    for mus, vs, ds, c in traj:
        U = mus[None, None] - LAM[..., None] * vs[None, None] - GAM[..., None] * ds[None, None]
        U = U - U.max(-1, keepdims=True); L = L - (U[..., c] - np.log(np.exp(U).sum(-1)))
    i = np.unravel_index(np.argmin(L), L.shape); return LAM[i], GAM[i]
def rk(x): return np.argsort(np.argsort(x))
def spear(a, b): return np.corrcoef(rk(a), rk(b))[0, 1]

K = (1, 3, 6, 9, 12, 15, 18, 21, 23); pref = collections.defaultdict(list)
rep = top3 = n = rep_hit = 0; um = []
print('user  lambda gamma | Spearman(fit on first k choices, GT utility) for k=' + ','.join(map(str, K)) + ' | spearman(util,momentum) identical/23 | repeat-last hits')
for uid, u in sorted(by.items(), key=lambda kv: int(kv[0].split('_')[1])):
    u.sort(key=lambda r: r['step']); T = sorted(snap(u[0]['prompt']))
    traj = []
    for r in u:
        s = snap(r['prompt'])
        traj.append(tuple(sc(np.array([s[t][f] for t in T])) for f in ('mu', 'var', 'mdd')) + (T.index(r['labels']['user_choice']),))
    gt = [-np.array([r['labels']['utility_rank'].index(t) for t in T]) for r in u]
    lam, g = fit(traj)
    for (mus, vs, ds, c), r in zip(traj, u):
        top3 += [T[i] for i in np.argsort(-(mus - lam * vs - g * ds))][:3] == r['labels']['utility_rank'][:3]; n += 1
    curve = []
    for k in K:
        l2, g2 = fit(traj[:k]); v = np.mean([spear(m - l2 * a - g2 * d, y) for (m, a, d, c), y in zip(traj, gt)])
        pref[k].append(v); curve.append(f'{v:.2f}')
    mom = [spear(-np.array([r['labels']['momentum_rank'].index(t) for t in T]), y) for r, y in zip(u, gt)]; um += mom
    ident = sum(r['labels']['utility_rank'] == r['labels']['momentum_rank'] for r in u)
    hits = sum(u[k]['labels']['user_choice'] == u[k - 1]['labels']['user_choice'] for k in range(1, len(u))); rep_hit += hits; rep += len(u) - 1
    print(f'{uid:7s} {lam:5.1f} {g:5.1f} | ' + ' '.join(curve) + f' | {np.mean(mom):.2f} {ident:2d}/23 | {hits}/22')
print(f'refit reproduces GT utility top-3: {top3}/{n}')
print('mean over users, fit on first k choices: ' + ', '.join(f'k={k}:{np.mean(v):.2f}' for k, v in pref.items()))
print(f'memoryless momentum vs GT utility: mean Spearman {np.mean(um):.2f}')
ch = [r['labels'] for r in rows]
print(f"user_choice: repeat-last {rep_hit}/{rep} = {rep_hit/rep:.0%}; utility top1 {sum(l['user_choice']==l['utility_rank'][0] for l in ch)}/230; momentum top1 {sum(l['user_choice']==l['momentum_rank'][0] for l in ch)}/230; safety top1 {sum(l['user_choice']==l['safety_rank'][0] for l in ch)}/230")
