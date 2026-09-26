"""M2 word as open positional conditions: margins of M2 in every forcing-cell condition (FLOAT, float64 data of the
catalogued M2, ~1e-15), cross-checked by vertex projections (separation gaps).  Writes runs/m2_margins.json.
Adapted from p2-s4-burns-scout/code/margins.py."""
import sys, json, math
import numpy as np
import mpmath as mp
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/code')
from m2word import LINKS_H, LINKS_P, LINKS_P_DISJ, SQ_F, om, D2R
DISJ = len(sys.argv) > 1 and sys.argv[1] == 'disj'
if DISJ:
    LINKS_P = LINKS_P_DISJ

mp.mp.dps = 30
B = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/data/basins_all.json'))
m = [b for b in B if abs(b['L'] - 4.678926432) < 1e-8][0]
Z = {i: (mp.mpf(q[0]), mp.mpf(q[1])) for i, q in enumerate(m['sq'])}
ANG = {i: mp.mpf(q[2]) for i, q in enumerate(m['sq'])}


def verts(q):
    x, y = Z[q]; a = ANG[q]; c, s = mp.cos(a), mp.sin(a)
    return [(x + (e1 * c - e2 * s) / 2, y + (e1 * s + e2 * c) / 2) for e1, e2 in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def nn(p, nomr):
    k = round((nomr - float(p)) / (math.pi / 2))
    return p + k * mp.pi / 2


rows = []
allmin = []
for (name, A, Bq, kind, nom) in LINKS_H + LINKS_P:
    nomr = nom * D2R
    pA, pB = ANG[A], ANG[Bq]
    rho = (1 + abs(mp.cos(pA - pB)) + abs(mp.sin(pA - pB))) / 2
    nA, nB = nn(pA, nomr), nn(pB, nomr)
    tA, tB = nn(pA, nomr + math.pi / 2), nn(pB, nomr + math.pi / 2)
    Dl = (Z[Bq][0] - Z[A][0], Z[Bq][1] - Z[A][1])
    dot = lambda a: mp.cos(a) * Dl[0] + mp.sin(a) * Dl[1]
    if kind == 'pp':
        cand = [('n_%d' % A, nA), ('n_%d' % Bq, nB)]; trans = [('t_%d' % A, tA), ('t_%d' % Bq, tB)]
    elif kind == 'nA':
        cand = [('n_%d' % A, nA)]; trans = [('t_%d' % A, tA), ('n_%d' % Bq, nB), ('t_%d' % Bq, tB)]
    else:
        cand = [('n_%d' % Bq, nB)]; trans = [('t_%d' % Bq, tB), ('n_%d' % A, nA), ('t_%d' % A, tA)]
    conds = []
    for (lab, a) in trans:
        val = dot(a)
        conds.append(dict(cond='|%s.D| < rho' % lab, value=float(val), margin=float(rho - abs(val))))
    for (lab, a) in cand:
        val = dot(a)
        conds.append(dict(cond='%s.D > -rho' % lab, value=float(val), margin=float(val + rho)))
    gaps = []
    for (lab, a) in cand:
        n = (mp.cos(a), mp.sin(a))
        pa = max(n[0] * v[0] + n[1] * v[1] for v in verts(A)); pb = min(n[0] * v[0] + n[1] * v[1] for v in verts(Bq))
        g_vert = pb - pa
        g_om = dot(a) - (abs(mp.cos(pA - a)) + abs(mp.sin(pA - a)) + abs(mp.cos(pB - a)) + abs(mp.sin(pB - a))) / 2
        gaps.append(dict(normal=lab, gap_vertex=float(g_vert), gap_omega=float(g_om)))
    mmin = min(c['margin'] for c in conds if c['cond'].startswith('|'))
    allmin.append((mmin, name))
    Dn = float(mp.sqrt(Dl[0] ** 2 + Dl[1] ** 2))
    rows.append(dict(link=name, A=A, B=Bq, kind=kind, rho=float(rho), conds=conds, gaps=gaps, min_transverse_margin=mmin, absDelta=Dn))
    print('%-3s %2d->%2d %-2s rho=%.5f |D|=%.4f minmargin=%.5f gaps %s' % (name, A, Bq, kind, float(rho), Dn, mmin,
          ', '.join('%s:%+.1e/%+.1e' % (g['normal'], g['gap_vertex'], g['gap_omega']) for g in gaps)))
allmin.sort()
print('binding transverse margins:', [(n_, round(m_, 5)) for m_, n_ in allmin])
m_all = [(c['margin'], r['absDelta'], r['link'], c['cond']) for r in rows for c in r['conds'] if c['cond'].startswith('|')]
m_h = [x for x in m_all if x[2].startswith('K')]


def radius(mlist, aa):
    ok = lambda rr: all(2 * rr + aa * (D + 1) < mm for (mm, D, _, _) in mlist)
    if not ok(0):
        return None
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if ok(mid): lo = mid
        else: hi = mid
    return lo


radii = {str(a): dict(h=radius(m_h, a * D2R), full=radius(m_all, a * D2R)) for a in (0.0, 0.1, 0.25, 0.5, 1.0, 2.0)}
print('centre radius r (2r + a(|D|+1) < margin) per angle radius a (deg):', radii)
json.dump(dict(rows=rows, binding=allmin, radii=radii, L=m['L'],
               note='FLOAT: float64 catalogue data of M2; margins of the open cell conditions'),
          open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/runs/m2_margins%s.json' % ('_disj' if DISJ else ''), 'w'), indent=1)
