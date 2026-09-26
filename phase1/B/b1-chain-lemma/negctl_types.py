"""negctl_types.py -- (1) proper negative controls for Theorem 5.2 (the bound must FAIL when a
hypothesis is dropped); (2) chain type (Mx,My,k) of every catalogue basin with L < 4.71 (FLOAT preview for B2).
Observation recorded: Theorem 5.2 never uses disjointness of interiors (only containment + admitted
orderings), so overlapping configurations are NOT a negative control; dropping the min(0,g) correction
or dropping containment are."""
import sys, json, math, random
HERE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma'
sys.path.insert(0, HERE)
import chainlib
from chainlib import ChainDP, chain_value, omega, reflect
rng = random.Random(77)
res = {}

class NoCorrDP(ChainDP):
    """WRONG on purpose: admits pairs with gap >= -tol but drops the min(0,g) correction"""
    def _chainpot(self, key_dir, psi, init, reverse=False):
        lib = self.lib; P = self.P; n = self.n
        c, s = lib.cos(psi), lib.sin(psi)
        proj = [c*x + s*y for (x, y, ph) in P]
        w = [omega(ph - psi, lib) for (x, y, ph) in P]
        order = sorted(range(n), key=lambda i: proj[i], reverse=reverse)
        pot = list(init); pred = [None]*n; gused = [None]*n
        for k, i in enumerate(order):
            for j in order[:k]:
                g = (proj[i] - proj[j]) - (w[i] + w[j])/2 if not reverse else (proj[j] - proj[i]) - (w[i] + w[j])/2
                if g >= -self.tol:
                    cand = pot[j] + (w[i] + w[j])/2          # no correction
                    if cand > pot[i]: pot[i] = cand; pred[i] = j; gused[i] = g
        return pot, pred, gused, w

cat = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-structure/basins_all.json'))
# (a') no correction, tol 0.2, on catalogue basins
cnt = 0; mx = -1
for bsn in cat[:60]:
    P = [tuple(v) for v in bsn['sq']]; L = bsn['L']
    best = -1
    for Q in (P, reflect(P, L)):
        dp = NoCorrDP(Q, L, tol=0.2)
        for k in range(0, 91):
            best = max(best, dp.bound(math.radians(k))[0])
    mx = max(mx, best - L); cnt += best > L + 1e-9
res['neg_a_no_correction_tol0.2'] = dict(basins=60, chain_gt_L=int(cnt), max_chain_minus_L=mx)
# (c') containment violated: shift one square of E1 partly outside the container
E1 = [tuple(v) for v in cat[0]['sq']]; U = cat[0]['L']
fired = 0; tried = 0
for i in range(17):
    for dx, dy in ((-0.3, 0), (0, -0.3), (0.3, 0), (0, 0.3)):
        P = list(E1); x, y, ph = P[i]; P[i] = (x + dx, y + dy, ph)
        V = [(x + dx + (e1*math.cos(ph) - e2*math.sin(ph))/2, y + dy + (e1*math.sin(ph) + e2*math.cos(ph))/2) for e1, e2 in ((1,1),(-1,1),(-1,-1),(1,-1))]
        outside = min(min(v[0], v[1], U - v[0], U - v[1]) for v in V) < -1e-9
        if not outside: continue
        tried += 1
        B, *_ = chain_value(P, U, tol=0.0, grid_deg=0.5, refine=False)
        fired += B > U + 1e-9
res['neg_c_containment_violated_E1_shifts'] = dict(configs_with_square_outside=tried, chain_gt_L=int(fired))
print(res)

# (2) chain types on the catalogue
def ctype(dp, info):
    """(Mx, My, k, middle list) from the argmax tree"""
    pr = info['pred']
    def chainlen(kind, i):
        n = 1
        while pr[kind][i] is not None: i = pr[kind][i]; n += 1
        return n
    i = info['ibest']
    lo = i; mids_lo = []
    while pr['p'][lo] is not None: mids_lo.append(lo); lo = pr['p'][lo]
    hi = i; mids_hi = []
    while pr['p2'][hi] is not None: mids_hi.append(hi); hi = pr['p2'][hi]
    mids = sorted(set(mids_lo + mids_hi) - {lo, hi})   # strictly between the two bent nodes
    Mx = chainlen('a', lo) + chainlen('a2', hi); My = chainlen('b', lo) + chainlen('b2', hi)
    return Mx, My, len(mids), lo, hi, mids
rows = []
for bi, bsn in enumerate(cat):
    L = bsn['L']
    if L > 4.71: continue
    P = [tuple(v) for v in bsn['sq']]
    B, cls, psi, info = chain_value(P, L, tol=1e-9, grid_deg=0.25)
    Q = P if cls == 'Q1' else reflect(P, L)
    dp = ChainDP(Q, L, tol=1e-9); Bp, info = dp.bound(psi)
    Mx, My, k, lo, hi, mids = ctype(dp, info)
    wmid = sum(omega(Q[m][2] - psi) for m in mids)
    c, s = math.cos(psi), math.sin(psi)
    formula = (Mx*c + My*s + wmid)/(c + s)
    rows.append(dict(idx=bi, L=L, chain=Bp, defect=L - Bp, psi_deg=math.degrees(psi), cls=cls, type=[Mx, My, k],
                     lo=lo, hi=hi, mids=mids, type_formula_value=formula, tight=bool(L - Bp < 1e-8)))
rows.sort(key=lambda r: r['L'])
from collections import Counter
res['catalogue_L_below_4.71'] = dict(n=len(rows), n_tight=sum(r['tight'] for r in rows),
    tight_types=Counter(tuple(r['type']) for r in rows if r['tight']).most_common(),
    nontight_types=Counter(tuple(r['type']) for r in rows if not r['tight']).most_common())
res['rows'] = rows
for r in rows[:40]:
    print(f"{r['L']:.9f} def={r['defect']:.2e} psi={r['psi_deg']:.4f} {r['cls']} type={tuple(r['type'])} lo={r['lo']} hi={r['hi']} mids={r['mids']} f={r['type_formula_value']:.9f}")
print(res['catalogue_L_below_4.71']['tight_types']); print(res['catalogue_L_below_4.71']['nontight_types'])
json.dump(res, open(HERE + '/results/negctl_types.json', 'w'), indent=1, default=str)
