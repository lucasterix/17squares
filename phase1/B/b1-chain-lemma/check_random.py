"""check_random.py -- numerical sanity checks (FLOAT) of the lemmas in chain_lemma.tex,
with negative controls.  Seeds fixed; results -> results/random_checks.json.
T1  separating-axis lemma (Lemma 2.3) vs an independent polygon-clipping overlap test
T2  deviation lemma (Lemma 3.2):  gap_u >= cos(eps) gap_n - |sin eps| T
T3  tilted 2-stack lemma (Lemma 4.2) and its corollary (Cor. 4.3)
T4  chain(P) <= L on random admissible packings + the 194 catalogue basins
T5  negative controls (the checks must be able to fail)
T6  s(5) and s(10) optimal packings: chain(P) = L, certificate type"""
import sys, json, math, random
import numpy as np
HERE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma'
sys.path.insert(0, HERE)
from chainlib import ChainDP, chain_value, omega, reflect
rng = random.Random(20260925)
res = {}

def verts(x, y, ph):
    c, s = math.cos(ph), math.sin(ph)
    return [(x + (e1*c - e2*s)/2, y + (e1*s + e2*c)/2) for e1, e2 in ((1,1),(-1,1),(-1,-1),(1,-1))]

def sat_gap(A, B):
    """max over the 8 face normals of (min_B n.x - max_A n.x) ; >=0 iff separable (Lemma 2.3)"""
    best = -1e9; bestn = None
    VA, VB = verts(*A), verts(*B)
    for ph in (A[2], A[2] + math.pi/2, B[2], B[2] + math.pi/2):
        for sgn in (1, -1):
            n = (sgn*math.cos(ph), sgn*math.sin(ph))
            g = min(n[0]*v[0] + n[1]*v[1] for v in VB) - max(n[0]*v[0] + n[1]*v[1] for v in VA)
            if g > best: best, bestn = g, n
    return best, bestn

def clip_area(A, B):
    """area of intersection of two convex polygons (Sutherland-Hodgman), independent of SAT"""
    P = verts(*A); Q = verts(*B)
    def inside(p, a, b): return (b[0]-a[0])*(p[1]-a[1]) - (b[1]-a[1])*(p[0]-a[0]) >= 0
    def inter(p, q, a, b):
        x1, y1 = p; x2, y2 = q; x3, y3 = a; x4, y4 = b
        den = (x1-x2)*(y3-y4) - (y1-y2)*(x3-x4)
        if abs(den) < 1e-300: return q
        t = ((x1-x3)*(y3-y4) - (y1-y3)*(x3-x4))/den
        return (x1 + t*(x2-x1), y1 + t*(y2-y1))
    out = P
    for i in range(4):
        a, b = Q[i], Q[(i+1) % 4]
        inp = out; out = []
        if not inp: break
        for j in range(len(inp)):
            p, q = inp[j-1], inp[j]
            if inside(q, a, b):
                if not inside(p, a, b): out.append(inter(p, q, a, b))
                out.append(q)
            elif inside(p, a, b): out.append(inter(p, q, a, b))
    if len(out) < 3: return 0.0
    return abs(sum(out[i][0]*out[(i+1) % len(out)][1] - out[(i+1) % len(out)][0]*out[i][1] for i in range(len(out))))/2

# ---------------- T1 ----------------
agree = dis = 0; skipped = 0; nsamp = 60000
for _ in range(nsamp):
    A = (0.0, 0.0, rng.uniform(-math.pi/4, math.pi/4))
    B = (rng.uniform(-1.6, 1.6), rng.uniform(-1.6, 1.6), rng.uniform(-math.pi/4, math.pi/4))
    g, _ = sat_gap(A, B)
    ar = clip_area(A, B)
    if abs(g) < 1e-7 or (1e-10 < ar < 1e-7): skipped += 1; continue
    if (g >= 0) == (ar <= 1e-10): agree += 1
    else: dis += 1
res['T1_SAT_vs_clipping'] = dict(samples=nsamp, agree=agree, disagree=dis, skipped_near_degenerate=skipped)
print('T1', res['T1_SAT_vs_clipping'])

# ---------------- T2 ----------------
viol = 0; worst = 1e9; n2 = 0; tight_min = 1e9
for _ in range(40000):
    A = (0.0, 0.0, rng.uniform(-math.pi/4, math.pi/4))
    B = (rng.uniform(-1.6, 1.6), rng.uniform(-1.6, 1.6), rng.uniform(-math.pi/4, math.pi/4))
    g, n = sat_gap(A, B)
    if g < 0: continue
    eps = rng.uniform(-0.4, 0.4)
    ang = math.atan2(n[1], n[0]) + eps
    u = (math.cos(ang), math.sin(ang)); m = (-n[1], n[0])
    VA, VB = verts(*A), verts(*B)
    gu = min(u[0]*v[0] + u[1]*v[1] for v in VB) - max(u[0]*v[0] + u[1]*v[1] for v in VA)
    T = max(abs(m[0]*(b[0]-a[0]) + m[1]*(b[1]-a[1])) for a in VA for b in VB)
    lhs = gu - (math.cos(eps)*g - abs(math.sin(eps))*T)
    worst = min(worst, lhs); n2 += 1
    if lhs < -1e-12: viol += 1
res['T2_deviation'] = dict(samples=n2, violations=viol, min_slack=worst)
print('T2', res['T2_deviation'])

# ---------------- T3 ----------------
def S_formula(al, be, de, Dl, psi):
    c, s = math.cos(psi), math.sin(psi)
    return (c*omega(be)/2 + s*omega(al)/2 + s*(omega(al-de) + omega(be-de))/(2*math.cos(de))
            - s*Dl*math.tan(de) + omega(be-psi)/2)
def cor_formula(al, be, de, Dl, psi):
    c, s = math.cos(psi), math.sin(psi)
    kap = s if be >= 0 else 2*c - s
    return c + 2*s + kap*abs(math.sin(be))/2 - (2*c + s)*(1 - math.cos(be))/2 - s*Dl*math.tan(de)
viol = viol_c = 0; mins = 1e9; minc = 1e9; n3 = 0; tight = 1e9
for _ in range(60000):
    psi = rng.uniform(0, math.pi/2)
    al = rng.uniform(-math.pi/4, math.pi/4); be = rng.uniform(-math.pi/4, math.pi/4)
    de = al if rng.random() < 0.5 else be
    xA = omega(al)/2 + rng.choice([0, rng.uniform(0, 1)]); yA = omega(al)/2 + rng.choice([0, rng.uniform(0, 1)])
    xB = omega(be)/2 + rng.choice([0, rng.uniform(0, 1)])
    r4 = rng.choice([0, rng.uniform(0, 0.5)])
    nA = -math.sin(de)*xA + math.cos(de)*yA
    nB = nA + (omega(al-de) + omega(be-de))/2 + r4
    yB = (nB + math.sin(de)*xB)/math.cos(de)
    # hypotheses: check the separating line really separates (A below B along n_delta)
    n = (-math.sin(de), math.cos(de))
    VA, VB = verts(xA, yA, al), verts(xB, yB, be)
    sep = min(n[0]*v[0]+n[1]*v[1] for v in VB) - max(n[0]*v[0]+n[1]*v[1] for v in VA)
    assert sep > -1e-12, sep
    assert min(v[0] for v in VA) > -1e-12 and min(v[1] for v in VA) > -1e-12 and min(v[0] for v in VB) > -1e-12
    u = (math.cos(psi), math.sin(psi))
    top = max(u[0]*v[0] + u[1]*v[1] for v in VB)
    Dl = xA - xB
    sl = top - S_formula(al, be, de, Dl, psi); mins = min(mins, sl)
    if sl < -1e-12: viol += 1
    slc = top - cor_formula(al, be, de, Dl, psi); minc = min(minc, slc)
    if slc < -1e-12: viol_c += 1
    n3 += 1
    if xA == omega(al)/2 and yA == omega(al)/2 and xB == omega(be)/2 and r4 == 0:
        tight = min(tight, abs(sl))
res['T3_tilted_stack'] = dict(samples=n3, violations_lemma=viol, min_slack_lemma=mins,
                               violations_corollary=viol_c, min_slack_corollary=minc,
                               max_abs_slack_when_all_hyp_tight=tight)
print('T3', res['T3_tilted_stack'])
# quantification at E1's direction: min over small tilt boxes of S-(c+2s) with Delta in [0,0.0376] (E1 slide of 2)
psiE = math.radians(50.19504102023220494)
cE, sE = math.cos(psiE), math.sin(psiE)
quant = {}
for tau in (0.5, 1, 2, 5, 10, 14):
    tr = math.radians(tau); m = 1e9
    for al in np.linspace(-tr, tr, 41):
        for be in np.linspace(-tr, tr, 41):
            for de in (al, be):
                for Dl in (0.0, 0.0376):
                    m = min(m, S_formula(al, be, de, Dl, psiE) - (cE + 2*sE))
    quant[f'tilt<= {tau} deg, Delta in {{0,0.0376}}'] = m
res['T3_E1_quantification_min_S_minus_c_plus_2s'] = quant
print('T3q', quant)

# ---------------- T4 ----------------
def random_packing(n, L, tries=20000):
    P = []
    for _ in range(tries):
        if len(P) == n: break
        ph = rng.choice([0.0, rng.uniform(-math.pi/4, math.pi/4)])
        w = omega(ph)
        x = rng.uniform(w/2, L - w/2); y = rng.uniform(w/2, L - w/2)
        # snap to walls sometimes, to create contacts/anchors
        if rng.random() < 0.3: x = w/2
        if rng.random() < 0.3: y = w/2
        Q = (x, y, ph)
        if all(sat_gap(Q, R)[0] >= 0 for R in P): P.append(Q)
    return P
viol = 0; worst = -1e9; n4 = 0; tight4 = 0
for k in range(300):
    n = rng.randint(3, 9); L = rng.uniform(2.5, 4.0)
    P = random_packing(n, L)
    if len(P) < 2: continue
    B, cls, psi, info = chain_value(P, L, tol=0.0, grid_deg=1.0, refine=False)
    worst = max(worst, B - L); n4 += 1
    if B > L + 1e-12: viol += 1
res['T4_random_packings'] = dict(packings=n4, violations=viol, max_chain_minus_L=worst)
print('T4', res['T4_random_packings'])
cat = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-structure/basins_all.json'))
rows = []; viol = 0; worstc = -1e9
for bi, bsn in enumerate(cat):
    P = [tuple(v) for v in bsn['sq']]; L = bsn['L']
    B, cls, psi, info = chain_value(P, L, tol=1e-9, grid_deg=0.25)
    rows.append((L, B, L - B, cls, math.degrees(psi)))
    worstc = max(worstc, B - L)
    if B > L + 1e-8: viol += 1
rows.sort()
res['T4_catalogue'] = dict(basins=len(cat), violations_chain_gt_L_plus_1em8=viol, max_chain_minus_L=worstc,
                          lowest12=[dict(L=r[0], chain=r[1], defect=r[2], cls=r[3], psi_deg=r[4]) for r in rows[:12]],
                          n_defect_lt_1em8=sum(1 for r in rows if r[2] < 1e-8),
                          n_defect_lt_1em8_below_4p70=sum(1 for r in rows if r[2] < 1e-8 and r[0] < 4.70))
print('T4cat', json.dumps(res['T4_catalogue'], indent=0)[:2500])

# ---------------- T5 negative controls ----------------
neg = {}
# (a) admitting relations with overlapping projections (tol=0.2) must be able to break chain<=L
cnt = 0; mx = -1e9
for k in range(200):
    n = rng.randint(4, 9); L = rng.uniform(2.5, 4.0)
    P = random_packing(n, L)
    B, *_ = chain_value(P, L, tol=0.2, grid_deg=1.0, refine=False)
    mx = max(mx, B - L); cnt += (B > L + 1e-9)
neg['a_tol0.2_overlapping_relations'] = dict(packings=200, chain_gt_L=cnt, max_chain_minus_L=mx)
# (b) E1 placed in a smaller container (hypothesis 'inside C' violated): bound exceeds the fake side
e1 = [tuple(v) for v in cat[0]['sq']]; U = cat[0]['L']
dp = ChainDP(e1, U - 1e-3)
Bb, info = dp.bound(psiE)
neg['b_E1_fake_side_U-1e-3'] = dict(bound=Bb, fake_side=U - 1e-3, bound_exceeds_fake_side=Bb > U - 1e-3)
# (c) random configurations WITH overlaps (not packings): chain can exceed L
cnt = 0
for k in range(300):
    n = rng.randint(4, 9); L = rng.uniform(2.5, 4.0)
    P = []
    for _ in range(n):
        ph = rng.choice([0.0, rng.uniform(-math.pi/4, math.pi/4)]); w = omega(ph)
        P.append((rng.uniform(w/2, L - w/2), rng.uniform(w/2, L - w/2), ph))
    ok = all(sat_gap(P[i], P[j])[0] >= 0 for i in range(n) for j in range(i+1, n))
    B, *_ = chain_value(P, L, tol=0.0, grid_deg=1.0, refine=False)
    if (not ok) and B > L + 1e-9: cnt += 1
neg['c_overlapping_configs_with_chain_gt_L'] = cnt
res['T5_negative_controls'] = neg
print('T5', neg)

# ---------------- T6 s(5), s(10) ----------------
r2 = math.sqrt(2)
L5 = 2 + 1/r2
P5 = [(0.5, 0.5, 0.0), (L5-0.5, 0.5, 0.0), (0.5, L5-0.5, 0.0), (L5-0.5, L5-0.5, 0.0), (L5/2, L5/2, math.pi/4)]
L10 = 3 + 1/r2
x0 = 2 + 1/(2*r2)
P10 = [(0.5, 0.5, 0.0), (0.5, 1.5, 0.0), (0.5, 2.5, 0.0),
       (1.5, 0.5, 0.0), (1.5, 1.5, 0.0), (1.5, L10-0.5, 0.0),
       (L10-0.5, 0.5, 0.0), (L10-0.5, 1.5, 0.0), (L10-0.5, L10-0.5, 0.0),
       (x0, x0, math.pi/4)]
small = {}
for name, P, L in (('s5', P5, L5), ('s10', P10, L10)):
    feas = min(sat_gap(P[i], P[j])[0] for i in range(len(P)) for j in range(i+1, len(P)))
    wall = min(min(min(v[0], v[1], L - v[0], L - v[1]) for v in verts(*q)) for q in P)
    B, cls, psi, info = chain_value(P, L, tol=1e-12, grid_deg=0.5)
    Q = P if cls == 'Q1' else reflect(P, L)
    dp = ChainDP(Q, L, tol=1e-12); Bq, inf2 = dp.bound(psi)
    small[name] = dict(L=L, min_pair_gap=feas, min_wall_margin=wall, chain=B, defect=L - B, psi_deg=math.degrees(psi),
                       cls=cls, certificate=[tuple((round(v, 12) if isinstance(v, float) else v) for v in e) for e in dp.explain(inf2)])
    print(name, small[name])
res['T6_small_cases'] = small
json.dump(res, open(HERE + '/results/random_checks.json', 'w'), indent=1, default=str)
