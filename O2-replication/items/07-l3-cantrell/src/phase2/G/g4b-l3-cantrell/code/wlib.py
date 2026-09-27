"""Core library for g4b-l3-cantrell (FLOAT scouting tool).

Basins: B004 = L3 (4.678574827), B006 = Cantrell (4.680125311) of phase1/B/b2-chain-census/data/basins_all_copy.json
(sorted by L).  One fixed frame = the data frame; angles signed, never folded per square.

Q(z,phi) closed unit square; a(d) = d.z - om(phi-psi)/2 for d = u_psi; om = |cos|+|sin|.
Separation A <_n B (n = u_psi):  n.(zB - zA) >= (om(phiA-psi) + om(phiB-psi))/2.
Forcing cell of a link (octagon lemma, disjunctive form): |m.Delta| <= rho for every axis m of A,B that is not a
candidate normal; n.Delta >= -rho for every candidate normal; rho = (1+om(phiA-phiB))/2, Delta = zB - zA.
"""
import json, math, itertools
import numpy as np
from scipy.optimize import linprog

D2R = math.pi / 180
U = 4.675530093604550951634
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell'
DATA = DIR + '/data/basins_all_copy.json'
IDX_L3, IDX_C = 4, 6


def om(a):
    return abs(math.cos(a)) + abs(math.sin(a))


def unit(a):
    return np.array([math.cos(a), math.sin(a)])


def verts(P):
    out = []
    for x, y, t in P:
        c, s = math.cos(t), math.sin(t)
        out.append([(x + (e1 * c - e2 * s) / 2, y + (e1 * s + e2 * c) / 2) for e1, e2 in ((1, 1), (-1, 1), (-1, -1), (1, -1))])
    return np.array(out)


def load_basin(idx):
    B = json.load(open(DATA))
    B.sort(key=lambda r: r['L'])
    P = np.array(B[idx]['sq'], float)
    V = verts(P)
    mn = V.reshape(-1, 2).min(0)
    mx = V.reshape(-1, 2).max(0)
    P[:, 0] -= mn[0]
    P[:, 1] -= mn[1]
    return P, float(max(mx - mn)), B[idx]


def mod90(a):
    """reduce angle (rad) to (-pi/4, pi/4]."""
    r = (a + math.pi / 4) % (math.pi / 2) - math.pi / 4
    return r


def pair_gaps(P, i, j):
    """list of (gap, psi) for the 8 signed axes of squares i, j; Delta = z_j - z_i; gap = n.Delta - sep."""
    D = P[j, :2] - P[i, :2]
    out = []
    for base in (P[i, 2], P[i, 2] + math.pi / 2, P[j, 2], P[j, 2] + math.pi / 2):
        for sgn in (0, math.pi):
            psi = base + sgn
            n = unit(psi)
            sep = 0.5 * (om(P[i, 2] - psi) + om(P[j, 2] - psi))
            out.append((float(n @ D - sep), psi))
    out.sort(key=lambda t: -t[0])
    return out


def is_normal_of(psi, phi, tol=1e-7):
    r = (psi - phi) % (math.pi / 2)
    return min(r, math.pi / 2 - r) < tol


def contacts(P, L, tol=1e-6):
    """pair contacts and wall contacts at a packing."""
    n = len(P)
    pc = []
    for i in range(n):
        for j in range(i + 1, n):
            g = pair_gaps(P, i, j)
            if g[0][0] < tol:
                near = [(gg, psi) for gg, psi in g if gg > g[0][0] - 1e-6]
                # distinct directions among near
                dirs = []
                for gg, psi in near:
                    if not any(abs(((psi - d) + math.pi) % (2 * math.pi) - math.pi) < 1e-6 for d in dirs):
                        dirs.append(psi)
                par = is_normal_of(P[i, 2], P[j, 2])
                psi = g[0][1]
                if par:
                    kind = 'pp'
                elif is_normal_of(psi, P[i, 2]):
                    kind = 'nA'
                else:
                    kind = 'nB'
                pc.append(dict(A=i, B=j, gap=g[0][0], psi=psi, kind=kind, ndirs=len(dirs), dirs=dirs))
    wc = []
    for i in range(n):
        w = 0.5 * om(P[i, 2])
        for (k, side) in ((0, 'L'), (1, 'B')):
            if P[i, k] - w < tol:
                wc.append((i, side, P[i, k] - w))
        for (k, side) in ((0, 'R'), (1, 'T')):
            if L - w - P[i, k] < tol:
                wc.append((i, side, L - w - P[i, k]))
    return pc, wc


def nearest_normal(phi, nom):
    k = round((nom - phi) / (math.pi / 2))
    return phi + k * math.pi / 2


class Word:
    """word = list of squares + links (name, A, B, kind, nominal direction rad).
    kind: 'pp' disjunction normal of A / normal of B (branch), 'nA', 'nB'.
    walls: which containment rows to include ('all' = all four walls for every word square)."""

    def __init__(self, squares, links):
        self.SQ = list(squares)
        self.IDX = {q: k for k, q in enumerate(self.SQ)}
        self.LINKS = list(links)
        self.NV = 2 * len(self.SQ) + 1
        self.IL = self.NV - 1

    def link_data(self, link, ang, which):
        name, A, B, kind, nom = link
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
        sep = 0.5 * (om(pA - psi) + om(pB - psi))
        return psi, sep, rho, axes

    def build(self, ang, branch=None, cells=True, drop=(), walls=None, extra=()):
        rows, rhs, tags = [], [], []
        NV, IL, IDX = self.NV, self.IL, self.IDX

        def add(coef, b, tag):
            rows.append(coef); rhs.append(b); tags.append(tag)
        for q in self.SQ:
            k = IDX[q]; w = 0.5 * om(ang[q])
            for c in (0, 1):
                if walls is None or (q, 'LB'[c]) in walls:
                    r = np.zeros(NV); r[2 * k + c] = -1; add(r, -w, ('wall', q, 'LB'[c]))
                if walls is None or (q, 'RT'[c]) in walls:
                    r = np.zeros(NV); r[2 * k + c] = 1; r[IL] = -1; add(r, -w, ('wall', q, 'RT'[c]))
        for link in self.LINKS:
            name, A, B, kind, nom = link
            if name in drop:
                continue
            which = (branch or {}).get(name, 0)
            psi, sep, rho, axes = self.link_data(link, ang, which)
            n = unit(psi); kA, kB = IDX[A], IDX[B]
            r = np.zeros(NV); r[2 * kB:2 * kB + 2] = -n; r[2 * kA:2 * kA + 2] = n
            add(r, -sep, ('sep', name))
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
        return np.array(rows), np.array(rhs), tags

    def lp(self, ang, branch=None, cells=True, drop=(), walls=None, extra=(), full=False):
        A, b, tags = self.build(ang, branch, cells, drop, walls, extra)
        c = np.zeros(self.NV); c[self.IL] = 1
        res = linprog(c, A_ub=A, b_ub=b, bounds=[(None, None)] * self.NV, method='highs-ds',
                      options=dict(primal_feasibility_tolerance=1e-10, dual_feasibility_tolerance=1e-10))
        if res.status != 0:
            return (math.inf, None, tags) if full else math.inf
        return (res.fun, res, tags) if full else res.fun

    def pp_active(self, ang, drop=()):
        return [l[0] for l in self.LINKS if l[3] == 'pp' and l[0] not in drop and abs(mod90(ang[l[1]] - ang[l[2]])) > 1e-15]

    def G(self, ang, cells=True, drop=(), walls=None, return_branch=False, active=None):
        if active is None:
            active = self.pp_active(ang, drop)
        best, bb = math.inf, None
        for bits in itertools.product((0, 1), repeat=len(active)):
            br = dict(zip(active, bits))
            v = self.lp(ang, br, cells, drop, walls)
            if v < best:
                best, bb = v, br
        return (best, bb) if return_branch else best
