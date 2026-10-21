#!/usr/bin/env python3
"""Independent exact (Fraction) replay of every constant and every algebraic
identity used in CM9 (NINE_DEGREE_THEOREM.tex at master commit 04b96a7).

Written by the Team A auditor cm9-audit-analytic.  It imports NOTHING from the
producer (no certify.py / replay.py / certificate.json); every constant is
recomputed from V = 11689/2500, W = 2289/2000, eps = 1/10^6 alone.

Replay (from the worktree root):
    /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/cm9-audit-analytic/check_constants.py
Expected last line:  ALL_CONSTANT_CHECKS_PASS (N checks)
Every check is an assert on exact rationals; never run with python -O.
"""
from fractions import Fraction as F
import itertools
import sys

if not __debug__:
    sys.exit("refusing to run with -O: assertions are the certificate")

N = 0


def ok(cond, label):
    global N
    assert cond, "FAILED: " + label
    N += 1


V = F(11689, 2500)
W = F(2289, 2000)
eps = F(1, 10**6)

b = 1 / W
E = (W - 1) ** 2 / 2
q = 1 - E - eps
G = V - 2 - 2 * b
w0 = 1 / G
Dcand = V - 1 - F(5, 2) * b - q
D = max(Dcand, G / 2)
T = W * W - 1
B = (6 * W - 2 * V + 4 * q) / T

# --- table of the article (line 241-247) --------------------------------
table = {
    "W": (W, F(2289, 2000)),
    "b": (b, F(2000, 2289)),
    "E": (E, F(83521, 8000000)),
    "q": (q, F(7916471, 8000000)),
    "G": (G, F(5311121, 5722500)),
    "w0": (w0, F(5722500, 5311121)),
    "D": (D, F(9186785081, 18312000000)),
    "T": (T, F(1239521, 4000000)),
    "B": (B, F(5896142, 1239521)),
}
for k, (mine, printed) in table.items():
    ok(mine == printed, "table value " + k)
ok(D == Dcand and Dcand > G / 2, "D = V-1-5b/2-q > G/2 (the max is the first entry)")

# --- immediate comparisons (line 149, 249-250) ---------------------------
ok(1 < W and W * W < 2, "1 < W < sqrt2 (W^2 < 2)")
ok(0 < b < G < 1, "b < G < 1 (and b > 0)")
ok(1 < w0 < W, "1 < w0 < W")
ok(0 < q < 1 - E, "0 < q < 1 - E")
ok(q < 1, "q < 1 (used for the outer offsets >= b/2)")
ok(2 * D < W, "2D < W (profile positive)")
ok(G > 0, "G > 0 so w0 = 1/G is defined")
ok(T > 0, "T = W^2 - 1 > 0")

# --- (eq:spacing), (eq:comparison), (eq:surplus) with printed margins ------
m1 = 2 * q - (V - 1 - 2 * b)
m2 = q - (V - 2 - b) / 2
m3 = W - 2 * D
m4 = w0 * W + 1 - 2 * D * (w0 + W)
m5 = B - (4 * V - 14)
ok(m1 == F(467008519, 9156000000) and m1 > 0, "eq:spacing (a) margin")
ok(m2 == F(1623008519, 18312000000) and m2 > 0, "eq:spacing (b) margin")
ok(m3 == F(1292256919, 9156000000) and m3 > 0, "W - 2D margin")
ok(m4 == F(158125428814199, 42488968000000000) and m4 > 0, "eq:comparison margin")
ok(m5 == F(42136531, 774700625) and m5 > F(1, 20), "eq:surplus margin > 1/20")
ok(14 + B > 4 * V, "14 + B > 4V (final contradiction)")

# --- derived facts used in the text (my own derivations) ------------------
# probe ordering and gaps from the pins 1+(2k-1)b/2 <= u_k <= V-1-(7-2k)b/2
lo = [1 + F(2 * k - 1, 2) * b for k in (1, 2, 3)]
hi = [V - 1 - F(7 - 2 * k, 2) * b for k in (1, 2, 3)]
ok(all(lo[k] <= hi[k] for k in range(3)), "pin intervals nonempty")
q1_lo, q1_hi = (lo[0] + lo[1]) / 2, (hi[0] + hi[1]) / 2
q2_lo, q2_hi = (lo[1] + lo[2]) / 2, (hi[1] + hi[2]) / 2
ok(q1_lo == 1 + b and q1_lo > q, "q1 >= 1+b > q = q0")
ok(q2_hi == V - 1 - b and q2_hi < V - q, "q2 <= V-1-b < V-q = q3")
ok(q1_hi - q == V - 1 - 2 * b - q and V - 1 - 2 * b - q < q, "gap q1-q0 <= V-1-2b-q < q")
ok((V - q) - q2_lo == V - 1 - 2 * b - q, "gap q3-q2 <= V-1-2b-q")
ok(hi[2] - lo[0] == V - 2 - b and (V - 2 - b) / 2 < q, "middle gap (u3-u1)/2 <= (V-2-b)/2 < q")
ok(hi[1] - lo[0] == G and hi[2] - lo[1] == G, "g1, g2 <= G from the pins")
# outer offsets in [b/2, D]
ok(lo[0] - q > b / 2, "u1 - q > b/2")
ok(hi[0] - q <= D, "u1 - q <= D")
ok(V - q - hi[2] > b / 2, "V - q - u3 > b/2")
ok(V - q - lo[2] <= D, "V - q - u3 <= D")
ok(G / 2 <= D and b / 2 < G / 2, "inner offsets g/2 in [b/2, G/2] subset [b/2, D]")
# profile values h(d) = (W-2d)/T in (0,1) on [b/2, D]
h = lambda d: (W - 2 * d) / T
ok(h(b / 2) == 1 / W and 1 / W < 1, "h(b/2) = 1/W < 1")
ok(h(D) > 0, "h(D) > 0")
# B is the sum of h over six offsets summing to V - 2q
ok(6 * W / T - 2 * (V - 2 * q) / T == B, "B = sum_k h(d_k) when sum d_k = V-2q")

# --- polynomial identities, proved by evaluation on a product grid ----------
# (a polynomial of degree <= k in a variable that vanishes at k+1 distinct
#  values of that variable for every grid value of the others is identically 0;
#  applied variable by variable this proves the identity)
pts = [F(n, 7) for n in range(2, 9)]  # 7 distinct points, degree <= 4 per variable
for Wv, w, d in itertools.product(pts, pts, pts):
    Tv = Wv * Wv - 1
    if Tv == 0:
        continue
    hv = (Wv - 2 * d) / Tv
    lhs = w - hv * (w * w - 1) - 2 * d
    rhs = (Wv - w) * (w * Wv + 1 - 2 * d * (w + Wv)) / Tv
    ok(lhs == rhs, "factored endpoint identity at a grid point")
    ok(Wv - hv * Tv == 2 * d, "ell_h(W) = 2d")
for w in pts:
    ell1 = w - (w * w - 1)
    ok((w + ell1) / 2 == 1 - (w - 1) ** 2 / 2, "(w+ell_1)/2 = 1-(w-1)^2/2")
    ok(w - (w * w - 1) / 2 == 1 - (w - 1) ** 2 / 2, "w-(w^2-1)/2 = 1-(w-1)^2/2")
    ok((w + 1 / w) / 2 >= 1, "(w+1/w)/2 >= 1")
# offset cancellation: (u1-q) + g1 + g2 + (V-q-u3) = V-2q, identically in u's
for u1, u2, u3 in itertools.product(pts, pts, pts):
    g1, g2 = u2 - u1, u3 - u2
    s6 = (u1 - q) + g1 / 2 + g1 / 2 + g2 / 2 + g2 / 2 + (V - q - u3)
    ok(s6 == V - 2 * q, "six-offset cancellation")
# sin 18 deg: (s-1)(4s^2+2s-1) = 4s^3-2s^2-3s+1 = (3s-4s^3)-(1-2s^2) up to sign
for s in pts:
    ok((s - 1) * (4 * s * s + 2 * s - 1) == -((3 * s - 4 * s**3) - (1 - 2 * s * s)),
       "triple/double angle factorisation")

# --- nine-degree comparison, no decimals -------------------------------------
# w(9deg)^2 = 1 + sin 18deg = (3 + sqrt5)/4 ; W > w(9deg) <=> 4W^2 - 3 > sqrt5
a = 4 * W * W - 3
ok(a > 0 and a * a > 5, "4W^2-3 > 0 and (4W^2-3)^2 > 5, hence W^2 > (3+sqrt5)/4")
ok(a == F(2239521, 1000000), "4W^2 - 3 = 2239521/1000000")
ok(a * a - 5 == F(15454309441, 10**12), "(4W^2-3)^2 - 5 = 15454309441/10^12")
# the V >= 5 control analytically: 6W-10+4(1-E)-6T = -6W(W-1)-2(W-1)^2 identically
for Wt in pts:
    Et = (Wt - 1) ** 2 / 2
    ok(6 * Wt - 10 + 4 * (1 - Et) - 6 * (Wt * Wt - 1) == -6 * Wt * (Wt - 1) - 2 * (Wt - 1) ** 2,
       "V=5 surplus identity")

# --- negative control: the same argument must NOT close at V >= 5 ------------
# (seventeen axis-parallel unit squares fit in side 5, all widths 1 <= W)
for Vt in (F(5), F(501, 100), F(6)):
    for Wt in (F(1001, 1000), F(21, 20), W, F(23, 20), F(14, 10)):
        Et = (Wt - 1) ** 2 / 2
        qt = 1 - Et  # supremum of admissible q (q < 1 - E)
        Tt = Wt * Wt - 1
        Bt_sup = (6 * Wt - 2 * Vt + 4 * qt) / Tt
        ok(not (14 + Bt_sup > 4 * Vt), "surplus fails at V >= 5 (negative control)")

print("ALL_CONSTANT_CHECKS_PASS (%d checks)" % N)
