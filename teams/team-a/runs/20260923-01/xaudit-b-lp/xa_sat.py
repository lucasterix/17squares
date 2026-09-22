"""Sanity replay of the 8-branch SAT disjunction (Theorem 3 of Team B DERIVATION.tex)
against exact polygon clipping.  The PROOF is in AUDIT.md; this is a finite check.
Deterministic (seeded).  Replay: /opt/homebrew/bin/python3 xa_sat.py"""
import random
from fractions import Fraction as F
from xa_common import rot, square_vertices, overlap_area, branches

rng = random.Random(20260923)

def rt():
    return F(rng.randint(-41421, 41421), 100000)

def minkowski_K(csi, csj):
    """vertices of K = R_i Q + R_j Q (convex hull of pairwise vertex sums), CCW."""
    A = square_vertices((0, 0), csi); B = square_vertices((0, 0), csj)
    pts = list({(p[0] + q[0], p[1] + q[1]) for p in A for q in B})
    pts.sort()
    def cross(o, a, b):
        return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0: lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0: upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]

mism = 0; n = 0; touch_eq = 0; nonred = 0; par = 0; hull_bad = 0
for it in range(1500):
    ti, tj = rt(), rt()
    kind = it % 5
    if kind == 3:           # parallel mod 90
        tj = ti
    csi, csj = rot(ti), rot(tj)
    if kind == 4:           # theta_j = theta_i + 90 deg
        csj = (-csi[1], csi[0])
    ai = (F(0), F(0))
    K = minkowski_K(csi, csj)
    ne = len(K)
    parallel = (csi[0]*csj[0]+csi[1]*csj[1]) * (csi[0]*csj[1]-csi[1]*csj[0]) == 0
    if parallel:
        par += 1
        if ne != 4: hull_bad += 1
    elif ne != 8:
        hull_bad += 1
    # random centre difference, touching, perturbations, edge midpoints
    cand = [(F(rng.randint(-2000, 2000), 1000), F(rng.randint(-2000, 2000), 1000))]
    k = rng.randrange(ne)
    P, Qv = K[k], K[(k + 1) % ne]
    lam = F(rng.randint(0, 1000), 1000)
    edge_pt = (P[0] + lam * (Qv[0] - P[0]), P[1] + lam * (Qv[1] - P[1]))
    mid = ((P[0] + Qv[0]) / 2, (P[1] + Qv[1]) / 2)
    eps = F(1, 10**6)
    for scale in (F(1), 1 + eps, 1 - eps):
        cand.append((-scale * edge_pt[0], -scale * edge_pt[1]))
    for scale in (1 + eps, 1 - eps):
        cand.append((-scale * mid[0], -scale * mid[1]))
    for ci, d in enumerate(cand):
        aj = d
        vals, tau = branches(ai, csi, aj, csj)
        sat = any(v >= 0 for v in vals)
        A = square_vertices(ai, csi); B = square_vertices(aj, csj)
        disjoint = overlap_area(A, B) == 0
        n += 1
        if sat != disjoint:
            mism += 1
        if ci == 1 and not any(v == 0 for v in vals):
            mism += 1            # touching point must give equality in some branch
        elif ci == 1:
            touch_eq += 1
        if ci == 4 and not parallel:   # (1+eps)*midpoint: exactly one branch
            if sum(1 for v in vals if v >= 0) == 1: nonred += 1
            else: mism += 1
        if ci == 5 and sat:
            mism += 1
print("instances", n, "mismatches", mism, "touching-equalities", touch_eq,
      "non-redundancy hits", nonred, "parallel pairs", par, "hull-edge-count errors", hull_bad)
print("XA SAT CHECK", "PASS" if mism == 0 and hull_bad == 0 else "FAIL")
