"""M2 word as a linear programme with INDEPENDENT angles (FLOAT scouting tool, g4a-atlas-m2).
Adapted from p2-s4-burns-scout/code/word.py (own copy, M2 links).

Frame: the catalogued M2 (basins_all entry L = 4.678926432078, labels as in that file):
  axis frame: 15 (left wall), 14 (top-right corner), 12 (floor), 11 (bottom-right corner); pocket frame 16 (right wall),
  1 (top-left corner), 2 (left wall), 9 (floor);
  block squares 3, 8, 0, 13 at the common angle b = 40.5008 deg (face normals u = b, v = b + 90 deg);
  pocket squares 4 (signed -42.0125 deg, normal 137.99 deg) and 7 (42.6240 deg, normal 132.62 deg).
Angles are absolute (radians), one frame, never folded per square.

A square Q(z, phi) has support a(d) = d.z - om(phi - psi)/2 in direction d = u_psi (om = |cos| + |sin|).
Separation A <_n B (B on the n-side of A):  n.(zB - zA) >= (om(phiA - psi_n) + om(phiB - psi_n))/2.
Forcing cell of a link (B4 lemma link forcing, disjunctive form for parallel pairs, as in S4):
   |m.Delta| < rho for every axis m of A, B that is not a candidate normal, m.Delta > -rho for every candidate normal;
   rho = (1 + om(phiA - phiB))/2, Delta = zB - zA.
"""
import math, itertools
import numpy as np
from scipy.optimize import linprog

D2R = math.pi / 180
U = 4.675530093604550951634
LM2 = 4.678926432077857
BM2 = 40.50076030249 * D2R           # block angle of M2 (FLOAT, from the catalogue; F(BM2) = LM2 to 4e-17)
A4M2 = -42.012535 * D2R              # signed angle of square 4
A7M2 = 42.623972 * D2R               # signed angle of square 7
UN, VN = 40.5, 130.5                 # nominal directions (deg), used only to pick the nearest face normal

# h-word (forked chain, 8 squares, 7 links)
LINKS_H = [
    ('K1', 15, 3, 'nA', 0.0),     # vertex of 3 on the +x face of 15
    ('K2', 3, 8, 'pp', UN),       # block face contact
    ('K3', 8, 0, 'pp', UN),
    ('K4', 0, 14, 'nA', UN),      # vertex of 14 on the u face of 0
    ('K5', 13, 3, 'pp', VN),      # block face contact along v
    ('K6', 12, 13, 'nB', VN),     # vertex of 12 on the -v face of 13
    ('K7', 12, 11, 'pp', 0.0),    # 11 right of 12 (axis)
]
# pocket links (stressed at M2): P1-P4 through square 4, P5 16 on 11, P6-P7 bottom row, P8-P9 through square 7
LINKS_P = [
    ('P1', 4, 3, 'nA', 138.0),    # vertex of 3 on the 137.99 face of 4
    ('P2', 13, 4, 'nA', UN),      # vertex of 4 on the u face of 13
    ('P3', 4, 8, 'nB', VN),       # vertex of 4 on the -v face of 8
    ('P4', 16, 4, 'nB', 138.0),   # vertex of 16 on the -42 face of 4
    ('P5', 11, 16, 'pp', 90.0),   # 16 on 11 (axis)
    ('P6', 9, 13, 'nB', UN),      # vertex of 9 on the -u face of 13
    ('P7', 2, 9, 'pp', 0.0),      # 9 right of 2 (axis)
    ('P8', 8, 7, 'nB', 132.6),    # vertex of 8 on the -47.4 face of 7
    ('P9', 7, 1, 'nA', 132.6),    # vertex of 1 on the 132.6 face of 7
]
SQ_H = [15, 3, 8, 0, 14, 13, 12, 11]
SQ_F = SQ_H + [4, 16, 9, 2, 7, 1]
BLOCK = [3, 8, 0, 13]
FRAME_H = [15, 14, 12, 11]
FRAME_P = [16, 9, 2, 1]


def om(a):
    return abs(math.cos(a)) + abs(math.sin(a))


def nearest_normal(phi, nom_rad):
    k = round((nom_rad - phi) / (math.pi / 2))
    return phi + k * math.pi / 2


def unit(a):
    return np.array([math.cos(a), math.sin(a)])


def m2_angles(b=BM2, a4=A4M2, a7=A7M2, dev=None):
    ang = {}
    for q in SQ_F:
        if q in BLOCK:
            ang[q] = b
        elif q == 4:
            ang[q] = a4
        elif q == 7:
            ang[q] = a7
        else:
            ang[q] = 0.0
    if dev:
        for q, d in dev.items():
            ang[q] += d
    return ang


def link_data(link, ang, which):
    name, A, B, kind, nom = link
    nom = nom * D2R
    pA, pB = ang[A], ang[B]
    rho = 0.5 * (1 + om(pA - pB))
    nA, nB = nearest_normal(pA, nom), nearest_normal(pB, nom)
    tA, tB = nearest_normal(pA, nom + math.pi / 2), nearest_normal(pB, nom + math.pi / 2)
    if kind == 'pp':
        psi = nA if which == 0 else nB
        axes = [(nA, 'C'), (nB, 'C'), (tA, 'T'), (tB, 'T')]
    elif kind == 'nA':
        psi = nA
        axes = [(nA, 'C'), (tA, 'T'), (nB, 'T'), (tB, 'T')]
    else:
        psi = nB
        axes = [(nB, 'C'), (tB, 'T'), (nA, 'T'), (tA, 'T')]
    rhs = 0.5 * (om(pA - psi) + om(pB - psi))
    return psi, rhs, rho, axes


def build(ang, links, sq, branch=None, cells=True, extra=()):
    idx = {q: k for k, q in enumerate(sq)}
    NV = 2 * len(sq) + 1; IL = NV - 1
    rows, rhs, tags = [], [], []

    def add(coef, b, tag):
        rows.append(coef); rhs.append(b); tags.append(tag)
    for q in sq:
        k = idx[q]; w = 0.5 * om(ang[q])
        for c in (0, 1):
            r = np.zeros(NV); r[2 * k + c] = -1; add(r, -w, ('wall', q, c, 'lo'))
            r = np.zeros(NV); r[2 * k + c] = 1; r[IL] = -1; add(r, -w, ('wall', q, c, 'hi'))
    for link in links:
        name, A, B, kind, nom = link
        which = (branch or {}).get(name, 0)
        psi, sep, rho, axes = link_data(link, ang, which)
        n = unit(psi); kA, kB = idx[A], idx[B]
        r = np.zeros(NV); r[2 * kB:2 * kB + 2] = -n; r[2 * kA:2 * kA + 2] = n; add(r, -sep, ('sep', name))
        if cells:
            for (a, kd) in axes:
                m = unit(a)
                r = np.zeros(NV); r[2 * kB:2 * kB + 2] = -m; r[2 * kA:2 * kA + 2] = m
                add(r, rho, ('cell', name, kd, 'lo'))
                if kd == 'T':
                    r = np.zeros(NV); r[2 * kB:2 * kB + 2] = m; r[2 * kA:2 * kA + 2] = -m
                    add(r, rho, ('cell', name, kd, 'hi'))
    for (coef, b, tag) in extra:
        add(coef, b, tag)
    return np.array(rows), np.array(rhs), tags, NV


def word_lp(ang, links, sq, branch=None, cells=True, want_x=False):
    A, b, tags, NV = build(ang, links, sq, branch, cells)
    c = np.zeros(NV); c[NV - 1] = 1
    res = linprog(c, A_ub=A, b_ub=b, bounds=[(None, None)] * NV, method='highs-ds',
                  options=dict(primal_feasibility_tolerance=1e-10, dual_feasibility_tolerance=1e-10))
    if res.status != 0:
        return (math.inf, None) if want_x else math.inf
    return (res.fun, res) if want_x else res.fun


def G(ang, links=None, sq=None, cells=True, return_branch=False):
    """min over the branches of the parallel links whose two squares have different angles."""
    links = LINKS_H if links is None else links
    sq = SQ_H if sq is None else sq
    active = [l[0] for l in links if l[3] == 'pp' and abs(ang[l[1]] - ang[l[2]]) > 1e-15]
    best, bb = math.inf, None
    for bits in itertools.product((0, 1), repeat=len(active)):
        br = dict(zip(active, bits))
        v = word_lp(ang, links, sq, br, cells)
        if v < best:
            best, bb = v, br
    return (best, bb) if return_branch else best


def F_chain(b):
    c, s = math.cos(b), math.sin(b)
    return (2 + 3 * c + 2 * s + 2 * c * s + s * s) / (1 + c * s)


if __name__ == '__main__':
    a = m2_angles()
    print('F(bM2) = %.12f  LM2 = %.12f' % (F_chain(BM2), LM2))
    print('G_h(cells) = %.12f  G_h(nocells) = %.12f' % (G(a), G(a, cells=False)))
    print('G_full(cells) = %.12f  G_full(nocells) = %.12f' % (G(a, LINKS_H + LINKS_P, SQ_F), G(a, LINKS_H + LINKS_P, SQ_F, cells=False)))
    for db in (-4.0, -2.0, -1.0, -0.5, 0.0, 0.5, 1.0):
        b = BM2 + db * D2R
        aa = m2_angles(b)
        print('b=%.4f  G_h=%.9f F=%.9f  G_full(a4,a7 fixed)=%.9f' % (b / D2R, G(aa), F_chain(b), G(aa, LINKS_H + LINKS_P, SQ_F)))


# disjunctive (two-candidate) form of the near-degenerate pocket links P1, P2, P3, P8 (vertex near the end of a face):
# the separating normal may be either square's normal nearest the nominal direction (octagon lemma, disjunctive cell)
_DISJ = ('P1', 'P2', 'P3', 'P8')
LINKS_P_DISJ = [((l[0], l[1], l[2], 'pp', l[4]) if l[0] in _DISJ else l) for l in LINKS_P]
