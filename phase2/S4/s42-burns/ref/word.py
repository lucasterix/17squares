"""Burns word as a linear programme with INDEPENDENT angles (FLOAT scouting tool, p2-s4-burns-scout).

Frame: Burns's own frame (data burns_F2_exact.json): corner square 3 bottom-left, 2-stack 6/8 top-right on the
right wall, strut 9 on 13 at the right wall, top-row square 16.  Block squares 14,1,4,11,10 at signed angle
-39.63 deg == 50.37 deg (mod 90).  Angles are signed, one frame, never folded per square.

A square Q(z,phi) has support a(d) = d.z - om(phi-psi)/2 in direction d = u_psi (om = |cos|+|sin|).
Separation A <_n B  (B on the n-side of A):  n.(zB - zA) >= (om(phiA-psi_n) + om(phiB-psi_n))/2.
Forcing cell of a link (B4 Lemma link forcing, disjunctive version for parallel pairs):
   |n.Delta| <= rho for every axis n of A,B that is not a candidate separating normal,
   n.Delta >= -rho for every candidate normal;   rho = (1 + om(phiA - phiB))/2,  Delta = zB - zA.
Given disjointness and the (open) cell, one of the candidate separations holds (octagon lemma).

word_lp(angles, branch, cells) returns min L over centres subject to containment + the 11 link separations
(branch picks the candidate normal of each parallel link) + (optionally) the closed cell conditions.
"""
import math, itertools
import numpy as np
from scipy.optimize import linprog

D2R = math.pi/180
SQ = [3, 14, 1, 4, 6, 8, 11, 10, 9, 13, 16]          # the 11 word squares
IDX = {q: k for k, q in enumerate(SQ)}
BLOCK = [14, 1, 4, 11, 10]
FRAME = [3, 6, 8, 9, 13, 16]
U_DEG, V_DEG, E2_DEG = 50.0, 140.0, 90.0             # nominal directions (only used to pick the nearest normal)
# links: (A, B, kind, nominal direction in deg).  kind: 'pp' parallel pair (normal of A or of B),
# 'nA' separation along the normal of A, 'nB' along the normal of B.
LINKS = [
    ('L1',  3, 14, 'nB', U_DEG),   # vertex (1,1) of 3 on the -u face of 14
    ('L2', 14,  1, 'pp', U_DEG),   # block face contact
    ('L3',  1,  4, 'pp', U_DEG),
    ('L4',  4,  6, 'nA', U_DEG),   # corner (L-1,L-2) of 6 on the u face of 4
    ('L5',  6,  8, 'pp', E2_DEG),  # 2-stack 6/8
    ('L6', 14, 11, 'pp', U_DEG),
    ('L7', 11, 10, 'pp', U_DEG),
    ('L8',  4, 10, 'pp', V_DEG),   # 10 stacked on 4
    ('L9',  9,  4, 'nB', V_DEG),   # strut: corner (L-1,2) of 9 on the -v face of 4
    ('L10', 13, 9, 'pp', E2_DEG),  # 9 on 13
    ('L11', 10, 16, 'nB', E2_DEG), # top vertex of 10 under the bottom face of 16
]
PP = [l[0] for l in LINKS if l[3] == 'pp']
LB = 4.67764829496513302001086524375556655       # Burns quintic root
BB = 50.3681187724468378772369089402 * D2R          # Burns block angle (chain direction), rad
U = 4.675530093604550951634


def om(a):
    return abs(math.cos(a)) + abs(math.sin(a))


def nearest_normal(phi, nom_rad):
    """face normal angle phi + k pi/2 closest to the nominal direction."""
    k = round((nom_rad - phi)/(math.pi/2))
    return phi + k*math.pi/2


def unit(a):
    return np.array([math.cos(a), math.sin(a)])


def burns_angles(b=BB, dev=None):
    """block squares at b (+ deviations), frame at 0 (+ deviations). dev: dict square -> radians."""
    ang = {q: (b if q in BLOCK else 0.0) for q in SQ}
    if dev:
        for q, d in dev.items():
            ang[q] += d
    return ang


def link_data(link, ang, which):
    """returns (normal angle psi, rhs of separation, rho, list of (axis angle, kind)) for Delta = zB - zA.
    kind 'T' transverse (|n.Delta|<=rho), 'C' candidate (n.Delta >= -rho)."""
    name, A, B, kind, nom = link
    nom = nom*D2R
    pA, pB = ang[A], ang[B]
    rho = 0.5*(1 + om(pA - pB))
    nA, nB = nearest_normal(pA, nom), nearest_normal(pB, nom)
    tA, tB = nearest_normal(pA, nom + math.pi/2), nearest_normal(pB, nom + math.pi/2)
    if kind == 'pp':
        psi = nA if which == 0 else nB
        axes = [(nA, 'C'), (nB, 'C'), (tA, 'T'), (tB, 'T')]
    elif kind == 'nA':
        psi = nA
        axes = [(nA, 'C'), (tA, 'T'), (nB, 'T'), (tB, 'T')]
    else:
        psi = nB
        axes = [(nB, 'C'), (tB, 'T'), (nA, 'T'), (tA, 'T')]
    rhs = 0.5*(om(pA - psi) + om(pB - psi))
    return psi, rhs, rho, axes


NV = 2*len(SQ) + 1
IL = NV - 1


def build(ang, branch=None, cells=True, tband=None, extra=()):
    """constraint rows A_ub z <= b_ub for the LP in z = (x_3,y_3,x_14,y_14,...,L).
    branch: dict link name -> 0/1 (normal of A / of B) for 'pp' links (default 0).
    tband: optional dict link -> (lo, hi) restricting the transverse coordinate along the FIRST transverse axis.
    """
    rows, rhs, tags = [], [], []
    def add(coef, b, tag):
        rows.append(coef); rhs.append(b); tags.append(tag)
    for q in SQ:
        k = IDX[q]; w = 0.5*om(ang[q])
        for c in (0, 1):
            r = np.zeros(NV); r[2*k + c] = -1; add(r, -w, ('wall', q, c, 'lo'))        # -x <= -w
            r = np.zeros(NV); r[2*k + c] = 1; r[IL] = -1; add(r, -w, ('wall', q, c, 'hi'))  # x - L <= -w
    for link in LINKS:
        name, A, B, kind, nom = link
        which = (branch or {}).get(name, 0)
        psi, sep, rho, axes = link_data(link, ang, which)
        n = unit(psi); kA, kB = IDX[A], IDX[B]
        r = np.zeros(NV); r[2*kB:2*kB+2] = -n; r[2*kA:2*kA+2] = n; add(r, -sep, ('sep', name))
        if cells:
            first_T = True
            for (a, kd) in axes:
                m = unit(a)
                r = np.zeros(NV); r[2*kB:2*kB+2] = -m; r[2*kA:2*kA+2] = m     # -m.Delta <= rho
                add(r, rho, ('cell', name, kd, 'lo'))
                if kd == 'T':
                    lo, hi = -rho, rho
                    if tband and name in tband and first_T:
                        lo, hi = max(lo, tband[name][0]), min(hi, tband[name][1])
                        r2 = np.zeros(NV); r2[2*kB:2*kB+2] = -m; r2[2*kA:2*kA+2] = m
                        rows[-1] = r2; rhs[-1] = -lo
                    r = np.zeros(NV); r[2*kB:2*kB+2] = m; r[2*kA:2*kA+2] = -m    # m.Delta <= hi
                    add(r, hi, ('cell', name, kd, 'hi'))
                    first_T = False
    for (coef, b, tag) in extra:
        add(coef, b, tag)
    return np.array(rows), np.array(rhs), tags


def word_lp(ang, branch=None, cells=True, tband=None, extra=(), want_x=False):
    A, b, tags = build(ang, branch, cells, tband, extra)
    c = np.zeros(NV); c[IL] = 1
    res = linprog(c, A_ub=A, b_ub=b, bounds=[(None, None)]*NV, method='highs-ds',
                  options=dict(primal_feasibility_tolerance=1e-10, dual_feasibility_tolerance=1e-10))
    if res.status != 0:
        return (math.inf, None) if want_x else math.inf
    if want_x:
        return res.fun, res
    return res.fun


def branches(active=None):
    """all branch dicts over the parallel links in `active` (default all)."""
    act = PP if active is None else [p for p in PP if p in active]
    for bits in itertools.product((0, 1), repeat=len(act)):
        yield dict(zip(act, bits))


def G(ang, active=None, cells=True, tband=None, return_branch=False):
    """min over the branches of the parallel links whose two squares have different angles."""
    if active is None:
        active = []
        for (name, A, B, kind, nom) in LINKS:
            if kind == 'pp' and abs(ang[A] - ang[B]) > 1e-15:
                active.append(name)
    best, bb = math.inf, None
    for br in branches(active):
        v = word_lp(ang, br, cells, tband)
        if v < best:
            best, bb = v, br
    return (best, bb) if return_branch else best


def f_chain(b):
    c, s = math.cos(b), math.sin(b)
    return (3 + 2*c + 3*s)/(c + s)


def h_pocket(b):
    c, s = math.cos(b), math.sin(b)
    return 1 + (s*c + s*s + 3*s + 2*c*c + 2*c)/(1 + c*s)


if __name__ == "__main__":
    import time
    t0 = time.time()
    print("f(bB), h(bB), LB:", f_chain(BB), h_pocket(BB), LB)
    for db in (-1.0, -0.3, 0.0, 0.3, 1.0):
        b = BB + db*D2R
        a = burns_angles(b)
        print("b=%.4f deg  LP(cells)=%.12f  LP(nocells)=%.12f  max(f,h)=%.12f" %
              (b/D2R, word_lp(a), word_lp(a, cells=False), max(f_chain(b), h_pocket(b))))
    print("time %.2fs" % (time.time() - t0))
