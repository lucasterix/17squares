"""Deliverable (1): Burns word as open positional conditions (forcing cells, B4 Lemma 'link forcing',
disjunctive version for parallel pairs) and Burns's margins in every condition.  FLOAT (F2 data, rational
dilation of Burns's packing, ~1e-11), cross-checked by a second evaluation using vertex projections.
Writes runs/margins.json."""
import sys, json, math
from fractions import Fraction as Fr
import numpy as np
import mpmath as mp
sys.path.insert(0, '.')
from word import LINKS, SQ, BLOCK, FRAME, om, nearest_normal, D2R, LB, BB, U

mp.mp.dps = 30
d = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-local-e1/burns_F2_exact.json'))
LF2 = Fr(d['L'])
Z, ANG = {}, {}
for i, q in enumerate(d['squares']):
    x, y, c, s = (Fr(q[k]) for k in ('x', 'y', 'cos', 'sin'))
    Z[i] = (mp.mpf(x.numerator)/x.denominator, mp.mpf(y.numerator)/y.denominator)
    ANG[i] = mp.atan2(mp.mpf(s.numerator)/s.denominator, mp.mpf(c.numerator)/c.denominator)
# represent block angles in (0, pi/2): data angle -39.63 deg + 90
ang = {}
for q in SQ:
    a = ANG[q]
    while a < -mp.pi/4: a += mp.pi/2
    while a >= mp.pi/4 + (mp.pi/2 if q in BLOCK else 0): a -= mp.pi/2
    if q in BLOCK and a < 0: a += mp.pi/2
    ang[q] = a
print("angles (deg):", {q: float(ang[q]*180/mp.pi) for q in SQ})


def verts(q):
    x, y = Z[q]; a = ANG[q]; c, s = mp.cos(a), mp.sin(a)
    return [(x + (e1*c - e2*s)/2, y + (e1*s + e2*c)/2) for e1, e2 in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


rows = []
allmin = []
for (name, A, B, kind, nom) in LINKS:
    nomr = nom*D2R
    pA, pB = ang[A], ang[B]
    rho = (1 + abs(mp.cos(pA - pB)) + abs(mp.sin(pA - pB)))/2
    nA = nearest_normal(float(pA), nomr); nB = nearest_normal(float(pB), nomr)
    # exact-ish normals in mp
    kA = round((nomr - float(pA))/(math.pi/2)); kB = round((nomr - float(pB))/(math.pi/2))
    nA = pA + kA*mp.pi/2; nB = pB + kB*mp.pi/2
    kAt = round((nomr + math.pi/2 - float(pA))/(math.pi/2)); kBt = round((nomr + math.pi/2 - float(pB))/(math.pi/2))
    tA = pA + kAt*mp.pi/2; tB = pB + kBt*mp.pi/2
    Dl = (Z[B][0] - Z[A][0], Z[B][1] - Z[A][1])
    dot = lambda a: mp.cos(a)*Dl[0] + mp.sin(a)*Dl[1]
    if kind == 'pp':
        cand = [('n_%d' % A, nA), ('n_%d' % B, nB)]; trans = [('t_%d' % A, tA), ('t_%d' % B, tB)]
    elif kind == 'nA':
        cand = [('n_%d' % A, nA)]; trans = [('t_%d' % A, tA), ('n_%d' % B, nB), ('t_%d' % B, tB)]
    else:
        cand = [('n_%d' % B, nB)]; trans = [('t_%d' % B, tB), ('n_%d' % A, nA), ('t_%d' % A, tA)]
    conds = []
    for (lab, a) in trans:
        val = dot(a)
        conds.append(dict(cond='|%s.D| < rho' % lab, value=float(val), margin=float(rho - abs(val))))
    for (lab, a) in cand:
        val = dot(a)
        conds.append(dict(cond='%s.D > -rho' % lab, value=float(val), margin=float(val + rho)))
    # separation gaps along the candidate normals (vertex projections, independent of the omega formula)
    gaps = []
    for (lab, a) in cand:
        n = (mp.cos(a), mp.sin(a))
        pa = max(n[0]*v[0] + n[1]*v[1] for v in verts(A)); pb = min(n[0]*v[0] + n[1]*v[1] for v in verts(B))
        g_vert = pb - pa
        g_om = dot(a) - (abs(mp.cos(pA - a)) + abs(mp.sin(pA - a)) + abs(mp.cos(pB - a)) + abs(mp.sin(pB - a)))/2
        gaps.append(dict(normal=lab, gap_vertex=float(g_vert), gap_omega=float(g_om)))
    mmin = min(c['margin'] for c in conds if c['cond'].startswith('|'))
    allmin.append((mmin, name))
    Dn = float(mp.sqrt(Dl[0]**2 + Dl[1]**2))
    rows.append(dict(link=name, A=A, B=B, kind=kind, rho=float(rho), conds=conds, gaps=gaps,
                     min_transverse_margin=mmin, absDelta=Dn))
    print("%-4s %2d->%2d %-2s rho=%.6f |D|=%.4f  gaps %s" % (name, A, B, kind, float(rho), Dn,
          ', '.join('%s:%+.1e/%+.1e' % (g['normal'], g['gap_vertex'], g['gap_omega']) for g in gaps)))
    for c in conds:
        print("        %-22s value=%+.6f  margin=%.6f" % (c['cond'], c['value'], c['margin']))
allmin.sort()
print("binding transverse margins:", [(n, round(m, 6)) for m, n in allmin])
# B1-style forcing radii: each candidate-excluding condition changes by <= 2 r + a(|D|+1) under centre moves r, angle moves a
m_all = []
for r in rows:
    for c in r['conds']:
        if c['cond'].startswith('|'):
            m_all.append((c['margin'], r['absDelta'], r['link'], c['cond']))
def radius_ok(rr, aa):
    return all(2*rr + aa*(D + 1) < m for (m, D, _, _) in m_all)
radii = {}
for aa_deg in (0.0, 0.1, 0.25, 0.5, 1.0, 2.0):
    aa = aa_deg*D2R; lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi)/2
        if radius_ok(mid, aa): lo = mid
        else: hi = mid
    radii[aa_deg] = lo if radius_ok(0, aa) else None
print("centre radius r allowed (2r + a(|D|+1) < m) for angle radius a (deg):", radii)
# chain and pocket identities at the data (FLOAT)
json.dump(dict(rows=rows, binding=allmin, radii_center_given_angle_deg=radii, L_F2=float(LF2),
               note='FLOAT: F2 data (rational dilation of Burns, ~1e-11); margins of the open cell conditions'),
          open('../runs/margins.json', 'w'), indent=1)
