#!/usr/bin/env python3
"""clip_check.py -- resolver wp147-analytic-f0 (WP147 audit item 3, containment clip).

Exact arithmetic only (fractions.Fraction and Python integers).  Imports NO producer
code.  The producer's formulas are re-derived here from the definitions; the frozen
file wp_verify.py (sha256 30cd14c9..., master commit 04b96a7) is only compared
textually by the separate grep shown in REPORT.md.

Checks:
  P1  exact polynomial identity  (1+2b-b^2)(1+a^2)-(1+2a-a^2)(1+b^2) = 2(b-a)(1-a-b-ab)
      (monotonicity of r without calculus).
  P2  exact polynomial identity  2(1+t^2)^2-(1+2t-t^2)^2 = (1-2t-t^2)^2  (r <= sqrt2/2).
  P3  TM = 1697/4096 satisfies sqrt2-1 < TM < 1.
  P4  the integer clip formula equals floor(2^S r(t0)) (floor direction), S=48, T=46.
  C1  the auditor's box [0,L'/2]^2 x [13575/32768, TM]: the contained placement
      c=(r(TM),r(TM)), tau=TM lies in the box but not in the clipped box.
  C2  a DISCARDED box (clipped x0 > x1) that contains a contained placement.
  C3  the same phenomenon for a t-interval of the dyadic form produced by repeated
      t-bisection of the default top box [7TM/8, TM] (t0 = TM(1-2^-13)).
  C4  a STRADDLING box t in [TM(1-2^-12), TM] (t0 < sqrt2-1 < t1) also removes that
      non-required placement, while 17 rational required taus satisfy r(tau) >= R/2^S.
  S1  (sample, labelled; not a proof) random dyadic boxes with t0 <= sqrt2-1 and
      random REQUIRED placements (tau <= sqrt2-1) always survive the clip.
Expected last line: ALL CHECKS PASS
"""
from fractions import Fraction as F
import math, random, sys

# ---------------------------------------------------------------- polynomials
def padd(p, q):
    r = dict(p)
    for k, v in q.items():
        r[k] = r.get(k, 0) + v
    return {k: v for k, v in r.items() if v != 0}

def pneg(p):
    return {k: -v for k, v in p.items()}

def pmul(p, q):
    r = {}
    for (i1, j1), v1 in p.items():
        for (i2, j2), v2 in q.items():
            k = (i1 + i2, j1 + j2)
            r[k] = r.get(k, 0) + v1 * v2
    return {k: v for k, v in r.items() if v != 0}

def const(c):
    return {(0, 0): F(c)} if c != 0 else {}

A = {(1, 0): F(1)}   # variable a
B = {(0, 1): F(1)}   # variable b

def f_num(x):        # 1 + 2x - x^2
    return padd(padd(const(1), pmul(const(2), x)), pneg(pmul(x, x)))

def one_plus_sq(x):  # 1 + x^2
    return padd(const(1), pmul(x, x))

ok_all = True
def check(name, cond):
    global ok_all
    print(("PASS " if cond else "FAIL ") + name)
    ok_all = ok_all and bool(cond)

lhs = padd(pmul(f_num(B), one_plus_sq(A)), pneg(pmul(f_num(A), one_plus_sq(B))))
rhs = pmul(pmul(const(2), padd(B, pneg(A))),
           padd(padd(padd(const(1), pneg(A)), pneg(B)), pneg(pmul(A, B))))
check("P1 identity (1+2b-b^2)(1+a^2)-(1+2a-a^2)(1+b^2) == 2(b-a)(1-a-b-ab)", lhs == rhs)

t = A
lhs2 = padd(pmul(const(2), pmul(one_plus_sq(t), one_plus_sq(t))), pneg(pmul(f_num(t), f_num(t))))
g = padd(padd(const(1), pneg(pmul(const(2), t))), pneg(pmul(t, t)))   # 1-2t-t^2
check("P2 identity 2(1+t^2)^2-(1+2t-t^2)^2 == (1-2t-t^2)^2", lhs2 == pmul(g, g))

# ---------------------------------------------------------------- exact data
TM = F(1697, 4096)
K, S, T = 14, 48, 46                 # certificate K=14; S=K+34, T=12+34
Lp = F(75264, 2 ** 14)               # L' = 147/32
check("L' == 147/32", Lp == F(147, 32))

def above_sqrt2m1(x):                # x > sqrt2-1  <=>  (1+x)^2 > 2  (x >= 0)
    return (1 + x) ** 2 > 2

def cosr(x): return (1 - x * x) / (1 + x * x)
def sinr(x): return 2 * x / (1 + x * x)
def r(x):    return (cosr(x) + sinr(x)) / 2

check("P3 TM > sqrt2-1 [(1+TM)^2-2 = %s]" % ((1 + TM) ** 2 - 2), above_sqrt2m1(TM))
check("P3 TM < 1", TM < 1)
check("r(x) == (1-x^2+2x)/(2(1+x^2)) at TM", r(TM) == (1 - TM * TM + 2 * TM) / (2 * (1 + TM * TM)))

def clip_int(t0i):
    """Re-derived: r(t0i/2^T) = (2^{2T} - t0i^2 + 2^{T+1} t0i) / (2(2^{2T} + t0i^2)),
    so floor(2^S r) is this integer quotient (numerator, denominator > 0 for 0<=t0i<2^T)."""
    one = 1 << (2 * T)
    num = (one - t0i * t0i + 2 * t0i * (1 << T)) << S
    den = 2 * (one + t0i * t0i)
    assert num > 0 and den > 0
    return num // den

def clip_frac(t0):
    return math.floor(F(2 ** S) * r(t0))

rng = random.Random(20260923)
samples = [0, 1, (1697 << 34) * 7 // 8, 1697 << 34, 13575 << 31] + \
          [rng.randrange(0, 1697 << 34) for _ in range(2000)]
ok = True
for t0i in samples:
    t0 = F(t0i, 2 ** T)
    R = clip_int(t0i)
    ok = ok and R == clip_frac(t0) and F(R, 2 ** S) <= r(t0) < F(R + 1, 2 ** S)
check("P4 integer clip == floor(2^S r(t0)) and R/2^S <= r(t0) (2005 dyadic t0 incl. edges)", ok)

def vertices(c, x):
    co, si = cosr(x), sinr(x)
    u, v = (co, si), (-si, co)
    return [(c[0] + e1 * u[0] / 2 + e2 * v[0] / 2, c[1] + e1 * u[1] / 2 + e2 * v[1] / 2)
            for e1 in (1, -1) for e2 in (1, -1)]

def contained(c, x, L):
    # closed square = convex hull of its vertices; [0,L]^2 is convex
    return all(0 <= px <= L and 0 <= py <= L for (px, py) in vertices(c, x))

# ---------------------------------------------------------------- C1 auditor's box
t0 = F(13575, 32768)
check("C1 t0 = 13575/32768 is dyadic at scale 2^T", (t0 * 2 ** T).denominator == 1)
check("C1 sqrt2-1 < t0 < TM", above_sqrt2m1(t0) and t0 < TM)
c = (r(TM), r(TM))
check("C1 placement contained in [0,L']^2 (min vertex x,y == 0: boundary contact)",
      contained(c, TM, Lp) and min(p[0] for p in vertices(c, TM)) == 0
      and min(p[1] for p in vertices(c, TM)) == 0)
check("C1 placement in box [0,L'/2]^2 x [t0,TM]", 0 <= c[0] <= Lp / 2 and t0 <= TM <= TM)
R = clip_int(int(t0 * 2 ** T))
gap_exact = (TM - t0) * ((1 + t0) * (1 + TM) - 2) / ((1 + t0 * t0) * (1 + TM * TM))
check("C1 r(t0)-r(TM) == (TM-t0)((1+t0)(1+TM)-2)/((1+t0^2)(1+TM^2)) > 0",
      r(t0) - r(TM) == gap_exact and gap_exact > 0)
check("C1 r(t0)-r(TM) > 2^-S, hence r(TM) < R/2^S: placement CLIPPED AWAY",
      gap_exact > F(1, 2 ** S) and c[0] < F(R, 2 ** S))
print("     r(t0)-r(TM) ~ %.4e (float print only), 2^-48 ~ %.4e" % (float(gap_exact), 2.0 ** -48))
check("C1 placement NOT required (tau = TM > sqrt2-1)", above_sqrt2m1(TM))

# ---------------------------------------------------------------- C2 discarded box
X = math.floor(F(2 ** S) * r(TM))
x0, x1 = X, X + 1                     # box [X,X+1]/2^S in x and in y, t in [t0,TM]
check("C2 contained placement c=(r(TM),r(TM)),tau=TM lies in [X,X+1]^2/2^S x [t0,TM]",
      F(x0, 2 ** S) <= c[0] <= F(x1, 2 ** S))
check("C2 clipped x0 = max(X,R) > x1 = X+1: box DISCARDED although it holds a contained placement",
      max(x0, R) > x1)

# ---------------------------------------------------------------- C3 bisection-form interval
TMs = 1697 << 34
t0b_i = TMs - (TMs >> 13)             # [7TM/8,TM] bisected 10 times toward TM: width TM/2^13
check("C3 TMs - TMs/2^13 exact (2^13 | TMs)", (TMs >> 13) << 13 == TMs)
t0b = F(t0b_i, 2 ** T)
check("C3 t0 = TM(1-2^-13) > sqrt2-1", above_sqrt2m1(t0b) and t0b == TM * (1 - F(1, 2 ** 13)))
Rb = clip_int(t0b_i)
check("C3 r(TM) < floor(2^S r(t0))/2^S: every box x-range containing r(TM) loses (r(TM),.,TM)",
      r(TM) < F(Rb, 2 ** S))
t9_i = TMs - (TMs >> 12)
check("C3' at width TM/2^12 the lower end t0 = TM(1-2^-12) < sqrt2-1 (straddling box)",
      not above_sqrt2m1(F(t9_i, 2 ** T)))
# C4: the STRADDLING box t in [TM(1-2^-12), TM] (t0 < sqrt2-1 < t1) also removes the
# contained, non-required placement (r(TM), r(TM), TM); required ones survive (Lemma C).
R4 = clip_int(t9_i)
check("C4 straddling box [TM(1-2^-12),TM]: r(TM) < floor(2^S r(t0))/2^S (non-required placement removed)",
      r(TM) < F(R4, 2 ** S))
t4 = F(t9_i, 2 ** T)
req_taus = [t4 + (F(14142135, 10 ** 7) - 1 - t4) * F(j, 16) for j in range(17)]  # 1.4142135 < sqrt2
check("C4 17 rational required tau in [t0, 0.4142135] (all <= sqrt2-1): r(tau) >= R/2^S (sample of Lemma C)",
      all((1 + x) ** 2 <= 2 and r(x) >= F(R4, 2 ** S) for x in req_taus))

# ---------------------------------------------------------------- S1 sample (labelled)
def below_sqrt2m1_or_eq(x):           # x <= sqrt2-1  <=>  (1+x)^2 <= 2 (never equal for rationals)
    return (1 + x) ** 2 <= 2

bad = 0
n_tested = 0
for _ in range(3000):
    # random dyadic box with t0 <= sqrt2-1 (at scale 2^T) and a random required tau in it
    t0i = rng.randrange(0, 1697 << 34)
    if not below_sqrt2m1_or_eq(F(t0i, 2 ** T)):
        continue
    t1i = rng.randrange(t0i, (1697 << 34) + 1)
    # required tau in [t0, min(t1, sqrt2-1)]: sample rationals and keep those <= sqrt2-1
    tau = F(t0i, 2 ** T) + F(rng.randrange(0, t1i - t0i + 1), 2 ** T) * F(rng.randrange(0, 1001), 1000)
    if not below_sqrt2m1_or_eq(tau):
        continue
    cx = r(tau) + F(rng.randrange(0, 10 ** 6), 10 ** 7)    # admissible: c_x >= r(tau)
    cy = r(tau) + F(rng.randrange(0, 10 ** 6), 10 ** 7)
    if not (cx <= Lp / 2 and cy <= Lp / 2 and contained((cx, cy), tau, Lp)):
        bad += 1; continue
    Rr = clip_int(t0i)
    n_tested += 1
    if not (cx >= F(Rr, 2 ** S) and cy >= F(Rr, 2 ** S)):
        bad += 1
check("S1 SAMPLE (not a proof): %d random required placements in boxes with t0<=sqrt2-1 all survive the clip" % n_tested,
      bad == 0 and n_tested > 1000)

print("ALL CHECKS PASS" if ok_all else "SOME CHECK FAILED")
sys.exit(0 if ok_all else 1)
