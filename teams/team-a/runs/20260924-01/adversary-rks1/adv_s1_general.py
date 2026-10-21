"""adv_s1_general.py -- adversary-rks1: own exact checks for the GENERALISED reduced S1
(TEAM-A-R02-C14RKS1 item 3 / my brief item 1).  Imports nothing from the producer.

Claim audited: if on a closed box sx*(Xb - Xa) >= 0 and sy*(Yb - Ya) >= 0 hold identically
(sx, sy in {+1,-1}), then the 8 S1 options
     x s1 s2 :  s1*dX + s2*dY/64 >= 1          y s1 s2 :  s1*dY + s2*dX/64 >= 1
(dX = Xb - Xa, dY = Yb - Ya) hold at a point of the box iff one of the two kept options
     x{sx}{sy}  or  y{sy}{sx}
holds there.

Checks (all exact):
  G1  for every (sx, sy) and every option o: kept_x - o (for x-options) and kept_y - o (for y-options)
      is a linear form lam*sx*dX + mu*sy*dY with lam, mu >= 0 (hence >= 0 on the closed quadrant,
      including its boundary dX = 0 or dY = 0);  the kept options are members of the 8.
  G2  the kept x-form equals |dX| + |dY|/64 and the kept y-form equals |dY| + |dX|/64 on the quadrant
      (checked on the 9 sign classes of (dX, dY) incl. zeros, exact random points).
  G3  Fix boxes (corner ranges [ks, ks+d] x [ls, ls+d]; the centre offset s/2 cancels in differences):
      the pairs of distinct cells whose difference signs are determined are exactly the 72 pairs that
      differ in both row and column, and for those the difference is bounded away from 0 by s - d > 0.
  G4  for EVERY hole pair (120), my own W14 and W+ core boxes (adv_row_eval.corner_bounds) lie inside
      the Fix boxes, so every diagonal pair of occupied cells is sign-determined at the root of every
      constant-hole job; report the number of determined pairs at the root (same-row/column pairs
      are never determined there).
  G5  12:21 : the four impossible options have box maximum < 1 (values reported), x++ and y-- are
      satisfiable on the box but dominated; kept = x+- (A + B/64), y-+ (B + A/64) with A = X21 - X12,
      B = Y12 - Y21.
Prints 'ADV S1 GENERAL PASS'.
"""
import itertools
import os
import random
import sys
from fractions import Fraction as F

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import adv_row_eval as E   # noqa: E402  (own code)

V, S, D = E.V, E.S, E.D
EPS = F(1, 64)


def fail(msg):
    raise SystemExit("ADV S1 GENERAL FAIL: " + msg)


def form(prim, s1, s2):
    """coefficients (cX, cY) of the option's linear form in (dX, dY)."""
    return (F(s1), F(s2) * EPS) if prim == "x" else (F(s2) * EPS, F(s1))


OPTS = [(p, a, b) for p in "xy" for a in (1, -1) for b in (1, -1)]


def G1():
    n = 0
    for sx, sy in itertools.product((1, -1), repeat=2):
        kx, ky = ("x", sx, sy), ("y", sy, sx)
        if kx not in OPTS or ky not in OPTS:
            fail("kept option not among the 8")
        for o in OPTS:
            k = kx if o[0] == "x" else ky
            ck, co = form(*k), form(*o)
            cx, cy = ck[0] - co[0], ck[1] - co[1]
            lam, mu = cx * sx, cy * sy          # difference = lam*(sx dX) + mu*(sy dY)
            if lam < 0 or mu < 0:
                fail("dominance fails for signs %s option %s" % ((sx, sy), o))
            n += 1
    return n


def G2(rng):
    n = 0
    for sx, sy in itertools.product((1, -1), repeat=2):
        for _ in range(400):
            dX = sx * F(rng.randint(0, 10 ** 6), rng.randint(1, 10 ** 6)) * rng.choice((0, 1, 1, 1))
            dY = sy * F(rng.randint(0, 10 ** 6), rng.randint(1, 10 ** 6)) * rng.choice((0, 1, 1, 1))
            kx = sx * dX + sy * dY * EPS
            ky = sy * dY + sx * dX * EPS
            if kx != abs(dX) + abs(dY) * EPS or ky != abs(dY) + abs(dX) * EPS:
                fail("kept form is not the absolute form")
            allv = [form(*o)[0] * dX + form(*o)[1] * dY for o in OPTS]
            if max(allv) != max(kx, ky):
                fail("8-option max differs from the kept max")
            n += 1
    return n


def fixbox(key):
    k, l = key
    return ((k * S, k * S + D), (l * S, l * S + D))


def sign_det(a, b):
    """signs of (b - a) for closed intervals a, b, or None (not determined)."""
    if b[0] - a[1] >= 0:
        return 1, b[0] - a[1]
    if b[1] - a[0] <= 0:
        return -1, a[0] - b[1]
    return None, None


def G3():
    cells = [(k, l) for k in range(4) for l in range(4)]
    det, und, gapmin = 0, 0, None
    for a, b in itertools.combinations(cells, 2):
        A, B = fixbox(a), fixbox(b)
        sx, gx = sign_det(A[0], B[0])
        sy, gy = sign_det(A[1], B[1])
        diag = a[0] != b[0] and a[1] != b[1]
        if (sx is not None and sy is not None) != diag:
            fail("Fix sign determination differs from 'differs in row and column' at %s %s" % (a, b))
        if diag:
            det += 1
            g = min(gx, gy)
            gapmin = g if gapmin is None else min(gapmin, g)
            if (sx > 0) != (b[0] > a[0]) or (sy > 0) != (b[1] > a[1]):
                fail("sign pattern")
        else:
            und += 1
    if det != 72 or und != 48 or gapmin != S - D:
        fail("counts %d %d gap %s" % (det, und, gapmin))
    return det, und, gapmin


def G4():
    cells = [(k, l) for k in range(4) for l in range(4)]
    worst_same = 0
    tot = 0
    for H in itertools.combinations(cells, 2):
        occ = [c for c in cells if c not in H]
        for wl in (False, True):
            px = E.corner_bounds(occ, 0, wl)
            py = E.corner_bounds(occ, 1, wl)
            for c in occ:
                fb = fixbox(c)
                if not (fb[0][0] <= px[0][c] <= px[1][c] <= fb[0][1] and fb[1][0] <= py[0][c] <= py[1][c] <= fb[1][1]):
                    fail("W14/W+ box not inside Fix for holes %s cell %s" % (H, c))
            for a, b in itertools.combinations(occ, 2):
                sx, _ = sign_det((px[0][a], px[1][a]), (px[0][b], px[1][b]))
                sy, _ = sign_det((py[0][a], py[1][a]), (py[0][b], py[1][b]))
                diag = a[0] != b[0] and a[1] != b[1]
                if diag and (sx is None or sy is None):
                    fail("diagonal pair not determined")
                if (not diag) and sx is not None and sy is not None:
                    worst_same += 1
        tot += 1
    return tot, worst_same


def G5():
    X12, X21 = fixbox((1, 2))[0], fixbox((2, 1))[0]
    Y12, Y21 = fixbox((1, 2))[1], fixbox((2, 1))[1]
    Alo, Ahi = X21[0] - X12[1], X21[1] - X12[0]
    Blo, Bhi = Y12[0] - Y21[1], Y12[1] - Y21[0]
    if not (Alo == Blo == S - D and Ahi == Bhi == S + D):
        fail("A, B ranges")
    # options in (A, B): dX = A, dY = -B
    out = {}
    for o in OPTS:
        cA, cB = form(*o)[0], -form(*o)[1]          # value = cA*A + cB*B
        mx = (cA * (Ahi if cA > 0 else Alo)) + (cB * (Bhi if cB > 0 else Blo))
        out["%s%s%s" % (o[0], "+" if o[1] > 0 else "-", "+" if o[2] > 0 else "-")] = mx
    imp = sorted(k for k, v in out.items() if v < 1)
    if imp != sorted(["x-+", "x--", "y++", "y+-"]):
        fail("impossible options %s" % imp)
    return {k: str(v) for k, v in sorted(out.items())}


def main():
    rng = random.Random(24092026)
    n1 = G1()
    n2 = G2(rng)
    d3 = G3()
    t4, same = G4()
    m5 = G5()
    print("G1 dominance forms checked:", n1)
    print("G2 exact points (absolute-form identity, 8-max = kept-max):", n2)
    print("G3 Fix: determined pairs", d3[0], "undetermined", d3[1], "min |difference| =", d3[2], "= s - d")
    print("G4 hole pairs checked", t4, "(W14 and W+ boxes inside Fix; all diagonal pairs determined);",
          "same-row/column pairs determined at root:", same)
    print("G5 12:21 box maxima of the 8 forms:", m5)
    print("ADV S1 GENERAL PASS")


if __name__ == "__main__":
    main()
