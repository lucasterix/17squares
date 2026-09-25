#!/usr/bin/env python3
"""btrans exact controls (stdlib, Fraction only, explicit raises; never run with -O).

Checks, on exact small legal packings of AXIS-PARALLEL unit squares:
 C1  a packing with B < 0 (boundary edge c=13/4 in (2,4), obtuse opposite angle):
     transfer identity, penalty proposition (exact squared form), S2-i identity.
 C2  flush-wall gap-2 packing (boundary edge c=4, OUTSIDE the penalty corollary):
     Delaunay checks, transfer identity, wall-frame, per-centre half-square
     inequality, S2-i identity and the S2-ii bound.
 C3  the same packing translated off the walls: exact counterexample to the
     proposed inequality P*: 1/2 - Delta(T_e) <= min(1/2, f_q).
 C4  family c=4 exactly: B_e = (d^2-1)/(4d) -> -infinity (no finite penalty at c>=4).
These are controls, not proofs; the proofs are in DERIVATION.md / STEP2.md.
"""
from fractions import Fraction as F
from itertools import combinations
import json, sys

COUNT = 0
def req(v, msg):
    global COUNT
    COUNT += 1
    if not v:
        raise ArithmeticError(msg)

def cross(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])
def d2(a, b):
    return (a[0]-b[0])**2 + (a[1]-b[1])**2
def cot_at(z, p, q):  # cotangent of the angle at z in triangle (p, z, q)
    return ((p[0]-z[0])*(q[0]-z[0]) + (p[1]-z[1])*(q[1]-z[1])) / abs(cross(z, p, q))
def parea(poly):
    if len(poly) < 3:
        return F(0)
    return abs(sum(x[0]*y[1]-y[0]*x[1] for x, y in zip(poly, poly[1:]+poly[:1])))/2
def clip_half(poly, nx, ny, k):  # keep {z: nx*z0 + ny*z1 >= k}
    out = []
    for p, q in zip(poly, poly[1:]+poly[:1]):
        dp = nx*p[0]+ny*p[1]-k; dq = nx*q[0]+ny*q[1]-k
        if dp >= 0:
            out.append(p)
        if (dp < 0 < dq) or (dq < 0 < dp):
            lam = dp/(dp-dq)
            out.append((p[0]+lam*(q[0]-p[0]), p[1]+lam*(q[1]-p[1])))
    return out
def square(p):
    x, y = p; h = F(1, 2)
    return [(x-h, y-h), (x+h, y-h), (x+h, y+h), (x-h, y+h)]
def incircle(a, b, c, d):  # CCW abc; >0 iff d strictly inside circumcircle
    rows = [(p[0]-d[0], p[1]-d[1], d2(p, d)) for p in (a, b, c)]
    x, y, z = rows
    return x[0]*(y[1]*z[2]-y[2]*z[1]) - x[1]*(y[0]*z[2]-y[2]*z[0]) + x[2]*(y[0]*z[1]-y[1]*z[0])

def packing_ok(pts, L):
    for p in pts:
        req(all(F(1, 2) <= v <= L-F(1, 2) for v in p), 'axis square inside [0,L]^2')
    for p, q in combinations(pts, 2):
        req(max(abs(p[0]-q[0]), abs(p[1]-q[1])) >= 1, 'interiors disjoint')

def fmass(p, L):  # f_p = |Q_p cap F| for an axis square
    sq = square(p)
    for nx, ny, k in [(1, 0, F(1, 2)), (-1, 0, -(L-F(1, 2))), (0, 1, F(1, 2)), (0, -1, -(L-F(1, 2)))]:
        sq = clip_half(sq, nx, ny, k)
    return 1 - parea(sq)

def pen_ok(c, cot):  # (c-2)/4*cot >= -(c-2)^2/(4 sqrt(c(4-c))), 2<c<4, exact
    req(F(2) < c < F(4), 'penalty domain')
    if cot >= 0:
        return True
    # cot >= (2-c)/sqrt(c(4-c))  <=>  cot^2 * c(4-c) <= (c-2)^2   (cot < 0)
    return cot*cot*c*(4-c) <= (c-2)**2

def analyse(pts, tris, boundary, L):
    packing_ok(pts, L)
    n = len(pts); b = len(boundary)
    bset = {tuple(sorted((i, j))) for i, j in zip(boundary, boundary[1:]+boundary[:1])}
    edges = {}; Tq = []; areas = []
    for t in tris:
        P = [pts[i] for i in t]
        req(cross(*P) > 0, 'CCW triangle')
        for i in set(range(n))-set(t):
            req(incircle(*P, pts[i]) <= 0, 'empty circumcircle')
        ar = parea(P); areas.append(ar); s = F(0)
        for i, j, k in [(t[0], t[1], t[2]), (t[1], t[2], t[0]), (t[2], t[0], t[1])]:
            ct = cot_at(pts[k], pts[i], pts[j]); w = max(F(0), d2(pts[i], pts[j])-2)/4
            edges.setdefault(tuple(sorted((i, j))), []).append((t, k, ct, w)); s += w*ct
        req(ar - s >= F(1, 2), 'q(T) >= 1/2')
        Tq.append(ar - s)
    E = sum(x - F(1, 2) for x in Tq); I = F(0); B = F(0); Bterms = {}
    for e, v in edges.items():
        req(len(v) == (1 if e in bset else 2), 'edge incidence')
        if len(v) == 2:
            req(v[0][2] + v[1][2] >= 0, 'Delaunay cot sum'); I += sum(x[2]*x[3] for x in v)
        else:
            Bterms[e] = v[0][2]*v[0][3]; B += Bterms[e]
    req(len(tris) == 2*n-b-2, 'Euler')
    A = parea([pts[i] for i in boundary])
    req(sum(areas) == A, 'cover')
    req(A == n - F(b, 2) - 1 + E + I + B, 'transfer identity')
    fm = {i: fmass(pts[i], L) for i in range(n)}
    # per-boundary-centre half-square inequality with the actual supporting line
    for idx, i in enumerate(boundary):
        pv = pts[boundary[idx-1]]; p = pts[i]; pn = pts[boundary[(idx+1) % b]]
        # supporting line: line of edge (p, pn); K on the left (CCW) -> keep outside part
        nx, ny = (pn[1]-p[1]), -(pn[0]-p[0])  # outward normal (right of edge direction)
        k = nx*p[0]+ny*p[1]
        outside = clip_half(square(p), nx, ny, k)
        req(parea(outside) == F(1, 2), 'supporting line bisects Q_p')
    wall_rhs = (L-1)**2 + 1 + sum(min(F(1, 2), fm[i]) for i in boundary) - I - B
    req(n <= wall_rhs, 'wall-frame inequality')
    return dict(n=n, b=b, A=A, E=E, I=I, B=B, Bterms=Bterms, f=fm, wall_rhs=wall_rhs,
                edges=edges, areas=dict(zip(tris, areas)), Tq=dict(zip(tris, Tq)))

def s2(res, pts, S_edges, apex_of, L):
    """S2-i identity and S2-ii bound. S_edges: boundary edges > sqrt2 whose other two
    edges are <= sqrt2; apex_of[e] = (triangle, apex index, h, m) with apex interior."""
    out = {}
    extra = F(0)
    for e in S_edges:
        (t, k, ct, w), = res['edges'][e]
        i, j = e
        req(d2(pts[i], pts[j]) > 2, 'S: long boundary edge')
        req(d2(pts[i], pts[k]) <= 2 and d2(pts[j], pts[k]) <= 2, 'S: other edges short')
        Et = res['Tq'][t] - F(1, 2); Be = res['Bterms'][e]; D = res['areas'][t]
        req(Et + Be == D - F(1, 2), 'S2-i identity E_T + B_e = Delta - 1/2')
        req(D - F(1, 2) > -F(1, 2), 'S2-i: adverse part < 1/2')
        c = d2(pts[i], pts[j])
        if c < 4:
            req(pen_ok(c, ct), 'penalty')
        term = F(1, 2) - D
        if e in apex_of:
            q, h, m = apex_of[e]
            req(k == q, 'apex')
            half = (F(1, 2) - m*h - res['f'][q])
            term = min(term, term - half) if half > 0 else term
        extra += term
        out[str(e)] = dict(c=str(c), E_T=str(Et), B_e=str(Be), Delta=str(D), net=str(term))
    return extra, out

report = {}
# C1: B<0 with 2<c<4
L1 = F(5, 2)
p1 = [(F(1, 2), F(1, 2)), (F(2), F(3, 2)), (F(1), F(3, 2))]  # A, B, M  (CCW)
r1 = analyse(p1, [(0, 1, 2)], [0, 1, 2], L1)
e = (0, 1)
req(r1['Bterms'][e] == F(-5, 32), 'C1 B term')
req(r1['B'] < 0, 'C1 B<0')
x1, o1 = s2(r1, p1, [e], {}, L1)
report['C1_Bneg'] = dict(B=str(r1['B']), E=str(r1['E']), S2=o1, wall_rhs=str(r1['wall_rhs']))

# C2: flush-wall gap 2 (c=4), interior apex q at height 1/2+1/4
L2 = F(3)
h = F(1, 4)
p2 = [(F(1, 2), F(1, 2)), (F(5, 2), F(1, 2)), (F(3, 2), F(5, 2)), (F(3, 2), F(1, 2)+h)]
tr2 = [(0, 1, 3), (1, 2, 3), (2, 0, 3)]
r2 = analyse(p2, tr2, [0, 1, 2], L2)
req(d2(p2[0], p2[1]) == 4, 'C2 c=4: outside penalty corollary')
x2, o2 = s2(r2, p2, [(0, 1)], {(0, 1): (3, h, F(1))}, L2)
req(r2['f'][3] == F(1, 2) - r2['areas'][(0, 1, 3)], 'C2 equality f_q = 1/2 - Delta')
# S2-ii global bound (only S-edge (0,1); others kept signed)
Bnot = sum(v for k2, v in r2['Bterms'].items() if k2 != (0, 1))
rhs2 = (L2-1)**2 + 1 + sum(min(F(1, 2), r2['f'][i]) for i in [0, 1, 2]) - r2['I'] - Bnot + x2
req(r2['n'] <= rhs2, 'C2 S2-ii bound')
report['C2_flush'] = dict(B=str(r2['B']), E=str(r2['E']), I=str(r2['I']), f={k2: str(v) for k2, v in r2['f'].items()},
                          wall_rhs=str(r2['wall_rhs']), s2ii_rhs=str(rhs2), S2=o2)

# C3: translate off the walls -> counterexample to P*
L3 = F(5)
p3 = [(x+1, y+1) for x, y in p2]
r3 = analyse(p3, tr2, [0, 1, 2], L3)
D3 = r3['areas'][(0, 1, 3)]
req(r3['f'][3] == 0, 'C3 f_q = 0')
req(F(1, 2) - D3 > min(F(1, 2), r3['f'][3]), 'C3: P* fails')
x3, o3 = s2(r3, p3, [(0, 1)], {(0, 1): (3, h, F(1))}, L3)
req(x3 == 0, 'C3: S2-ii absorbs the S-edge completely')
report['C3_offwall'] = dict(lhs=str(F(1, 2)-D3), f_q='0', S2=o3)

# C4: c = 4 family, apex at (1, d): B_e = (d^2-1)/(4d), unbounded below
fam = []
for kk in [2, 10, 100, 1000]:
    d = F(1, kk)
    A_, M_, B_ = (F(0), F(0)), (F(1), d), (F(2), F(0))
    req(max(abs(M_[0]-A_[0]), abs(M_[1]-A_[1])) >= 1 and max(abs(M_[0]-B_[0]), abs(M_[1]-B_[1])) >= 1, 'C4 disjoint')
    ct = cot_at(M_, A_, B_)
    Be = F(2, 4)*ct
    req(Be == (d*d-1)/(4*d), 'C4 formula')
    fam.append((str(d), str(Be)))
report['C4_c4_family'] = fam
report['checks'] = COUNT

def ser(o):
    if isinstance(o, dict):
        return {str(k): ser(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [ser(v) for v in o]
    return str(o) if isinstance(o, F) else o
s = json.dumps(ser(report), indent=2, sort_keys=True)
with open(sys.argv[1] if len(sys.argv) > 1 else 'BTRANS_CONTROLS.json', 'w', newline='\n') as fh:
    fh.write(s + '\n')
print(s)
