#!/usr/bin/env python3
"""Non-author exact control for TRIANGLE-AREA thm:reduction (A-026, lens 1).

Own code; does NOT import or run the author's check_formulas.py.
All arithmetic is fractions.Fraction.  Random rational sampling is a FINITE
control of formulas and branch bookkeeping, NOT a proof of the continuum
statement (the proof audit is in REPORT.txt).

Replay:  /opt/homebrew/bin/python3 teams/team-a/runs/20260925-13/tri-reduction/check_reduction.py
"""
from fractions import Fraction as F
import json, random, itertools, os, sys

def frame(q):
    d = 1 + q*q
    return ((1 - q*q)/d, 2*q/d)          # (c_q, s_q), exact unit vector

def J(u):
    return (-u[1], u[0])

def dot(a, b):
    return a[0]*b[0] + a[1]*b[1]

def hw(u, n):                               # half-width of unit square, frame u, along unit n
    return (abs(dot(n, u)) + abs(dot(n, J(u)))) / 2

def sep_directed(c1, u1, c2, u2, n):
    """weak separation with n.(c1-c2) >= h1+h2 (c1 on the positive side)."""
    d = (c1[0]-c2[0], c1[1]-c2[1])
    return dot(n, d) >= hw(u1, n) + hw(u2, n)

def normals(u1, u2):
    out = {}
    for name, u in (("1", u1), ("2", u2)):
        v = J(u)
        out["h+" + name] = u
        out["h-" + name] = (-u[0], -u[1])
        out["v+" + name] = v
        out["v-" + name] = (-v[0], -v[1])
    return out

def disjoint(c1, u1, c2, u2):
    return any(sep_directed(c1, u1, c2, u2, n) for n in normals(u1, u2).values())

# ---- the paper's rows ----
def A0(x, y, q): return x*(1+q*q) >= 1 + abs(q)
def A1(x, y, q): return x*(1-q*q) + 2*y*q >= 1 + abs(q)
def B0(z, t, r): return t*(1+r*r) >= 1 + abs(r)
def B1(z, t, r): return t*(1-r*r) - 2*z*r >= 1 + abs(r)
def RHS(q, r):   return (1+q*r)*(1+q*r+abs(r-q))
def Cq(x, y, z, t, q, r): return ((x-z)*(1-q*q) + 2*(y-t)*q)*(1+r*r) >= RHS(q, r)
def Cr(x, y, z, t, q, r): return ((x-z)*(1-r*r) + 2*(y-t)*r)*(1+q*q) >= RHS(q, r)

def domain(x, y, z, t, q, r):
    return (x >= 1 and t >= 1 and 0 < y < F(1, 2) and 0 < z < F(1, 2)
            and abs(q) <= F(4, 25) and abs(r) <= F(4, 25)
            and x*x+y*y < F(5, 4) and z*z+t*t < F(5, 4)
            and (x-z)**2 + (t-y)**2 <= 2 and x*t - y*z < 1)

def rnd(rng, lo, hi, den=10**6):
    return F(rng.randint(int(lo*den), int(hi*den)), den)

def main():
    res = {}
    rng = random.Random(20260925)
    O, E = (F(0), F(0)), (F(1), F(0))

    # 1. identities at random rational (q,r) in the enlarged box
    bad = 0
    for _ in range(2000):
        q, r = rnd(rng, -0.16, 0.16), rnd(rng, -0.16, 0.16)
        uq, ur = frame(q), frame(r)
        cosd = dot(uq, ur); sind = uq[0]*ur[1] - uq[1]*ur[0]
        S = (1 + abs(cosd) + abs(sind)) / 2
        ok = ((1+q*q)*(1+r*r) + (1-q*q)*(1-r*r) + 4*q*r == 2*(1+q*r)**2
              and cosd > 0 and 1 + q*r > 0
              and S*(1+q*q)*(1+r*r) == RHS(q, r)
              and hw(uq, E) + F(1, 2) == (1+abs(q))/(1+q*q))
        bad += (not ok)
    res["identities_bad"] = bad

    # 2. necessity-side bookkeeping on random rational configurations with
    #    |q|,|r| <= 3/20 (so |alpha|,|beta| < 3/10) and the port box; no D<1 imposed.
    stats = dict(n=0, excluded_normal_separates=0, A_mismatch=0, B_mismatch=0,
                 PR_mismatch=0, reflection_mismatch=0, disjoint_all=0)
    for _ in range(3000):
        x = rnd(rng, 1, 1.118); y = rnd(rng, 0.0001, 0.4999)
        z = rnd(rng, 0.0001, 0.4999); t = rnd(rng, 1, 1.118)
        if not (x*x+y*y < F(5, 4) and z*z+t*t < F(5, 4)):
            continue
        q, r = rnd(rng, -0.15, 0.15), rnd(rng, -0.15, 0.15)
        stats["n"] += 1
        P, R = (x, y), (z, t); uq, ur = frame(q), frame(r)
        # centre vs P: directed normals, P on + side means n.(P-0) >= ...
        nP = normals(E, uq)
        for k, n in nP.items():
            if k not in ("h+1", "h+2"):
                if sep_directed(P, uq, O, E, n) :
                    stats["excluded_normal_separates"] += 1
        if (sep_directed(P, uq, O, E, nP["h+1"]) != A0(x, y, q) or
                sep_directed(P, uq, O, E, nP["h+2"]) != A1(x, y, q)):
            stats["A_mismatch"] += 1
        nR = normals(E, ur)
        for k, n in nR.items():
            if k not in ("v+1", "v+2"):
                if sep_directed(R, ur, O, E, n):
                    stats["excluded_normal_separates"] += 1
        if (sep_directed(R, ur, O, E, nR["v+1"]) != B0(z, t, r) or
                sep_directed(R, ur, O, E, nR["v+2"]) != B1(z, t, r)):
            stats["B_mismatch"] += 1
        # P vs R: allowed directed normals h+ and v- of each outer square
        nPR = normals(uq, ur)
        for k, n in nPR.items():
            if k not in ("h+1", "h+2", "v-1", "v-2"):
                if sep_directed(P, uq, R, ur, n):
                    stats["excluded_normal_separates"] += 1
        if (sep_directed(P, uq, R, ur, nPR["h+1"]) != Cq(x, y, z, t, q, r) or
                sep_directed(P, uq, R, ur, nPR["h+2"]) != Cr(x, y, z, t, q, r)):
            stats["PR_mismatch"] += 1
        # reflection (X,Y)->(Y,X), rename: x'=t,y'=z,z'=y,t'=x,q'=-r,r'=-q
        xs, ys, zs, ts, qs, rs = t, z, y, x, -r, -q
        vminusP = sep_directed(P, uq, R, ur, nPR["v-1"])
        vminusR = sep_directed(P, uq, R, ur, nPR["v-2"])
        if (vminusP != Cr(xs, ys, zs, ts, qs, rs) or vminusR != Cq(xs, ys, zs, ts, qs, rs)
                or A0(x, y, q) != B0(zs, ts, rs) or A1(x, y, q) != B1(zs, ts, rs)
                or B0(z, t, r) != A0(xs, ys, qs) or B1(z, t, r) != A1(xs, ys, qs)
                or x*t - y*z != xs*ts - ys*zs):
            stats["reflection_mismatch"] += 1
        if disjoint(P, uq, O, E) and disjoint(R, ur, O, E) and disjoint(P, uq, R, ur):
            stats["disjoint_all"] += 1
    res["necessity_bookkeeping"] = stats

    # 3. exact controls
    def triple_ok(cs, us):
        pts = list(zip(cs, us))
        dis = all(disjoint(a[0], a[1], b[0], b[1]) for a, b in itertools.combinations(pts, 2))
        d2 = [ (a[0]-b[0])**2 + (a[1]-b[1])**2 for a, b in itertools.combinations(cs, 2)]
        (p0, p1, p2) = cs
        area2 = abs((p1[0]-p0[0])*(p2[1]-p0[1]) - (p1[1]-p0[1])*(p2[0]-p0[0]))
        return dis, [str(v) for v in d2], str(area2/2)
    res["sharp_example"] = triple_ok([(F(0), F(0)), (F(1), F(0)), (F(1, 2), F(1))], [E, E, E])
    res["owner_control"] = triple_ok([(F(0), F(0)), (F(11, 10), F(1, 10)), (F(1, 10), F(11, 10))], [E, E, E])
    # sharp example in normalised form: not in the domain (short-edge strictness, D<1)
    res["sharp_example_in_domain"] = domain(F(1), F(0), F(1, 2), F(1), F(0), F(0))

    # 4. negative control E1 (60-digit decimals as exact rationals): every triple
    #    with all squared centre distances <= 2 must have area >= 1/2
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.abspath(os.path.join(here, "../../../../.."))
    d = json.load(open(os.path.join(root, "archive/legacy_workspace/candidate_data.json")))
    C = [(F(s["x"]), F(s["y"])) for s in d["squares"]]
    tri, minarea, violations = 0, None, 0
    for a, b, c in itertools.combinations(range(len(C)), 3):
        pa, pb, pc = C[a], C[b], C[c]
        d2 = [(u[0]-v[0])**2 + (u[1]-v[1])**2 for u, v in ((pa, pb), (pa, pc), (pb, pc))]
        if max(d2) <= 2:
            tri += 1
            ar = abs((pb[0]-pa[0])*(pc[1]-pa[1]) - (pb[1]-pa[1])*(pc[0]-pa[0])) / 2
            minarea = ar if minarea is None or ar < minarea else minarea
            violations += (ar < F(1, 2))
    res["E1_triples_all_le_sqrt2"] = tri
    res["E1_min_area_float_label_only"] = None if minarea is None else float(minarea)
    res["E1_violations"] = violations
    print(json.dumps(res, indent=1))

if __name__ == "__main__":
    main()
