#!/usr/bin/env python
"""AUDIT: independent stress of Lemma SEP / ALG and of reduction R2.

(1) SEP/ALG vs an exact area oracle, on regimes the target did NOT use:
      - t exactly at the endpoints 0 and 1 and at f64(sqrt2-1) (w maximal)
      - EXACT tangency built from the criterion itself (dx = (1+w)/2 exactly),
        and the same displaced by -1/10^k (must flip to overlapping)
      - large separations, coincident squares, and squares separated only by a
        branch owned by the tilted square
(2) R2: for random centroids, at least one of the 8 D_4 images lands in
      T = {0 <= Y <= X <= L/2}   (the fundamental domain the lemma claims)
(3) R1+R2 jointly on random configurations: sort-by-x after the D_4 image.
"""
from fractions import Fraction as F
import random, sys, math, struct, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exactcheck import sep_criterion, overlap_area

def w_of(t): return (1 + 2*t - t*t)/(1 + t*t)
def cs(t):
    d = 1 + t*t
    return (1 - t*t)/d, 2*t/d

rng = random.Random(20260921)
bad = 0; nsep = 0; nov = 0; ntan = 0

TS = [F(0), F(1), F(float(math.sqrt(2)-1)), F(1,2), F(3,7), F(9,10), F(1,100)]

def tst(s1, s2, tag):
    global bad, nsep, nov
    sep = sep_criterion(s1, s2)
    ar = overlap_area(s1, s2)
    if sep: nsep += 1
    else: nov += 1
    if sep and ar > 0:
        bad += 1; print("MISMATCH[%s] criterion says SEPARATED, exact area %s" % (tag, ar), s1, s2)
    if (not sep) and ar == 0:
        bad += 1; print("MISMATCH[%s] criterion says OVERLAP, exact area 0" % tag, s1, s2)

# --- regime A: EXACT tangency along every one of the 8 branches, both owners
for t1 in TS:
    for t2 in TS:
        w = (1 + abs(0))  # placeholder
        # w(theta1-theta2) via the exact ALG identity:
        p = 1 + t1*t2; q = abs(t2-t1)
        D1 = 1+t1*t1; D2 = 1+t2*t2
        wD = 2*p*(p+q)/(D1*D2) - 1          # = w(theta1-theta2)
        c1, s1_ = cs(t1); c2, s2_ = cs(t2)
        r = (1 + wD)/2
        for (mx, my, owner) in [(c1, s1_, 1), (-s1_, c1, 1), (-c1, -s1_, 1), (s1_, -c1, 1),
                                (c2, s2_, 2), (-s2_, c2, 2), (-c2, -s2_, 2), (s2_, -c2, 2)]:
            # place square 2 exactly at distance r along the normal m (owner 1)
            # or square 1 at distance r along m from square 2 (owner 2)
            a1 = (F(0), F(0), t1)
            if owner == 1:
                a2 = (mx*r, my*r, t2)
            else:
                a2 = (-mx*r, -my*r, t2)
            ntan += 1
            tst(a1, a2, "tangent")
            # nudge inward by 1/10^6 -> must become overlapping
            d = F(1, 10**6)
            if owner == 1:
                a2n = (mx*(r-d), my*(r-d), t2)
            else:
                a2n = (-mx*(r-d), -my*(r-d), t2)
            sep = sep_criterion(a1, a2n); ar = overlap_area(a1, a2n)
            if sep != (ar == 0):
                bad += 1; print("MISMATCH[nudge]", a1, a2n, sep, ar)
            # nudge outward -> must stay separated
            if owner == 1:
                a2p = (mx*(r+d), my*(r+d), t2)
            else:
                a2p = (-mx*(r+d), -my*(r+d), t2)
            sep = sep_criterion(a1, a2p); ar = overlap_area(a1, a2p)
            if sep != (ar == 0):
                bad += 1; print("MISMATCH[nudge+]", a1, a2p, sep, ar)

# --- regime B: uniform random rationals with fine denominators
for k in range(40000):
    den = rng.choice([2,3,5,7,11,16,32,64,128,1000])
    def rs():
        return (F(rng.randrange(-3*den, 3*den+1), den),
                F(rng.randrange(-3*den, 3*den+1), den),
                F(rng.randrange(0, den+1), den))
    tst(rs(), rs(), "random")

# --- regime C: identical / concentric / translated-by-integer
for k in range(4000):
    t = F(rng.randrange(0,101),100)
    a = (F(rng.randrange(-20,21),10), F(rng.randrange(-20,21),10), t)
    tst(a, a, "identical")
    tst(a, (a[0], a[1], F(rng.randrange(0,101),100)), "concentric")
    tst(a, (a[0]+F(rng.randrange(-2,3)), a[1]+F(rng.randrange(-2,3)), F(rng.randrange(0,101),100)), "lattice")

print("SEP/ALG cross-check: mismatches = %d   (tangency cases %d, separated %d, overlapping %d)"
      % (bad, ntan, nsep, nov))

# ---------------- R2: D_4 fundamental-domain test
def d4_images(X, Y, L):
    out = []
    for sx in (0,1):
        for sy in (0,1):
            for sw in (0,1):
                x, y = X, Y
                if sx: x = L - x
                if sy: y = L - y
                if sw: x, y = y, x
                out.append((x, y))
    return out

badr = 0
for k in range(200000):
    L = rng.uniform(1.0, 6.0)
    X = rng.uniform(0, L); Y = rng.uniform(0, L)
    if not any(0 <= y <= x <= L/2 + 1e-15 for (x, y) in d4_images(X, Y, L)):
        badr += 1
print("R2 fundamental-domain failures over 200000 random centroids:", badr)

# ---------------- R1+R2 jointly on random *configurations*
badj = 0
for k in range(20000):
    n = rng.randrange(2, 18)
    L = rng.uniform(2.0, 6.0)
    xs = [rng.uniform(0, L) for _ in range(n)]
    ys = [rng.uniform(0, L) for _ in range(n)]
    ok = False
    for sx in (0,1):
        for sy in (0,1):
            for sw in (0,1):
                X = [L-v if sx else v for v in xs]
                Y = [L-v if sy else v for v in ys]
                if sw: X, Y = Y, X
                idx = sorted(range(n), key=lambda i: X[i])
                Xs = [X[i] for i in idx]; Ys = [Y[i] for i in idx]
                if sum(Ys) <= sum(Xs) + 1e-12 and sum(Xs) <= n*L/2 + 1e-12 and Xs == sorted(Xs):
                    ok = True
    if not ok: badj += 1
print("R1+R2 joint-normalisation failures over 20000 random configurations:", badj)
