"""Exact recomputation of Corollary 5's constants and thresholds (TEAM-B-R01-VOIDBUDGET).
Independent of the producer's C1.  Fractions / integers only.

Replay: python teams/team-b/runs/20260922-01/struct-void-adv/check_constants.py
"""
from fractions import Fraction as F

V = F(11689, 2500)
H = F(6686, 10000)
tan_tau = F(1, 64)
tan_t0 = F(3, 4)
ok = True


def chk(name, cond):
    global ok
    print(("  ok  " if cond else "  FAIL") + " " + name)
    ok = ok and cond


def dbl(tn):
    """(sin 2x, cos 2x) from tan x (exact)."""
    return 2 * tn / (1 + tn * tn), (1 - tn * tn) / (1 + tn * tn)


s2tau, c2tau = dbl(tan_tau)
s2t0, c2t0 = dbl(tan_t0)
chk("sin 2tau = 128/4097, cos 2tau = 4095/4097", (s2tau, c2tau) == (F(128, 4097), F(4095, 4097)))
chk("sin 2t0 = 24/25", s2t0 == F(24, 25))
ve = (s2t0 - s2tau) / 4
v0 = ve - F(1, 8)
chk("ve = 23782/102425", ve == F(23782, 102425))
chk("v0 = 87831/819400", v0 == F(87831, 819400))
# cos t + 4 sin tau < 1 for all t in [t0, pi/4]: cos t <= cos t0 = 4/5 and (4 sin tau)^2 = 16/4097 < (1/5)^2
chk("cos t0 = 4/5 (tan t0 = 3/4)", 1 / (1 + tan_t0 ** 2) == F(16, 25))
chk("16 sin^2 tau = 16/4097 < 1/25", 16 * tan_tau ** 2 / (1 + tan_tau ** 2) < F(1, 25))
# |Delta^-| = (sin2t - sin2tau)/(4 cos2tau) >= (sin 2t0 - sin 2tau)/4 on [t0, pi/4]  (sin 2t increasing there,
# numerator > 0, 0 < cos 2tau <= 1)
chk("numerator sin2t0 - sin2tau > 0 and 0 < cos 2tau <= 1", s2t0 - s2tau > 0 and 0 < c2tau <= 1)
# beta <= 1/8 trivially (sin <= 1).
# h* admissible for HALFVOID: h* <= 1/sqrt2 <=> 2 h*^2 <= 1 ; h* <= L/2 for L >= 4
chk("2 h*^2 <= 1", 2 * H * H <= 1)
# sin t >= h* <=> tilt >= asin(0.6686) ~ 41.96 deg (report only)


def psi(L, h):
    return L * L * h / (2 * (L + 2 * h))


ps = psi(V, H)
budget = V * V - 17
print(f"  psi(V,h*) = {ps} ~ {float(ps):.9f};  V^2-17 = {budget} = {float(budget):.8f}")
thr = {}
for k in range(5):
    rem = budget - k * ps
    if rem < 0:
        m = 0
    else:
        m = rem // v0 + 1          # least integer m with m v0 > rem
    thr[k] = int(m)
    print(f"  k={k}: remaining {float(rem):.6f}; least m1 with k psi + m1 v0 > V^2-17: {int(m)}"
          f"  (check: {float(k*ps + m*v0 - budget):+.6f} > 0, one less: {float(k*ps + (m-1)*v0 - budget):+.6f})")
chk("thresholds (4,0),(3,12),(2,23),(1,35),(0,46)", thr == {4: 0, 3: 12, 2: 23, 1: 35, 0: 46})
chk("k=4 alone: 4 psi(V,h*) > V^2-17 (HALFVOID)", 4 * ps > budget)
# monotonicity: d/dL [L^2 - 17 - k psi(L,h)] = 2L - k (h/2)(L^2+4hL)/(L+2h)^2 >= 2L - 2h > 0
# (the fraction is <= 1 since (L+2h)^2 = L^2+4hL+4h^2).  Exact spot check of increments on a grid:
prev = None
mono = True
for j in range(0, 200):
    L = F(4) + F(j, 200) * (V - 4)
    f = L * L - 17 - 4 * psi(L, H)
    if prev is not None and f <= prev:
        mono = False
    prev = f
chk("L^2-17-4psi(L,h*) strictly increasing on an exact grid of [4,V]", mono)
# m2-mixed thresholds (report): least (m1,m2) combos are not needed; ve/v0 ratio
print(f"  ve/v0 = {float(ve/v0):.4f}  (an untouched triangle counts as ~2.17 half-filled ones)")
print("VERDICT:", "PASS" if ok else "FAIL")
