#!/usr/bin/env python3
"""Objection resolver ff1-manuscript-audit-f1 (T3: sec:complement exactness).

Own exact kernel (fractions.Fraction only).  Nothing is imported from the
producer or from the auditor.  Every decision in the parts marked [CERT] is a
comparison of rationals, using rational enclosures of pi, sin and cos whose
direction is proved in the comments.  Parts marked [LABELLED] use data that are
decimal approximations (E1 at U) or grid searches, and are information only.

Replay:  /opt/homebrew/bin/python3 complement_check.py   (from this directory)
Expected last line:  ALL [CERT] CHECKS PASS
"""
from fractions import Fraction as F
from itertools import product
import json, os, subprocess, sys

L0 = F(11689, 2500)                      # = V
GAMMA = L0 - 4                           # 1689/2500
S = F(3937, 4000)
DD = L0 - 4 * S                          # d = 3693/5000
D = S + DD                               # 34457/20000
FAILS = []


def check(tag, ok, info=""):
    print(("[PASS] " if ok else "[FAIL] ") + tag + (("  " + info) if info else ""))
    if not ok:
        FAILS.append(tag)


# ---------------------------------------------------------------- enclosures
# Leibniz: for an alternating series whose terms decrease in absolute value
# to 0, the sum lies between any two consecutive partial sums.
def alt_bracket(terms):
    s, prev = F(0), None
    sums = []
    for t in terms:
        s += t
        sums.append(s)
    a, b = sums[-2], sums[-1]
    return (min(a, b), max(a, b))


def atan_b(x, n=40):            # 0 < x <= 1/5: |terms| x^(2k+1)/(2k+1) decrease
    return alt_bracket([(-1) ** k * x ** (2 * k + 1) / (2 * k + 1) for k in range(n)])


def fact(n):
    r = 1
    for i in range(2, n + 1):
        r *= i
    return r


def sin_b(x, n=14):             # 0 <= x <= 1: |terms| x^(2k+1)/(2k+1)! decrease
    if x == 0:
        return (F(0), F(0))
    assert 0 < x <= 1
    return alt_bracket([(-1) ** k * x ** (2 * k + 1) / fact(2 * k + 1) for k in range(n)])


def cos_b(x, n=14):             # 0 <= x <= 1: |terms| x^(2k)/(2k)! decrease
    if x == 0:
        return (F(1), F(1))
    assert 0 < x <= 1
    return alt_bracket([(-1) ** k * x ** (2 * k) / fact(2 * k) for k in range(n)])


a5, a239 = atan_b(F(1, 5)), atan_b(F(1, 239))
def floor_to(x, den=10 ** 9):
    return F((x.numerator * den) // x.denominator, den)


def ceil_to(x, den=10 ** 9):
    return F(-((-x.numerator * den) // x.denominator), den)


# Machin: pi = 16 atan(1/5) - 4 atan(1/239); then rounded OUTWARD to 1e-40.
PI_LO = floor_to(16 * a5[0] - 4 * a239[1], 10 ** 40)
PI_HI = ceil_to(16 * a5[1] - 4 * a239[0], 10 ** 40)


def rad_of_deg(deg):            # rational enclosure of deg*pi/180, rounded outward to 1e-30
    deg = F(deg)
    return (floor_to(deg * PI_LO / 180, 10 ** 30), ceil_to(deg * PI_HI / 180, 10 ** 30))


def w_bounds(xlo, xhi):
    """Enclosure of w(t)=cos t+sin t for every t in [xlo,xhi] within [0,3/4].
    w is increasing on [0,pi/4] (w' = cos-sin >= 0) and 3/4 < pi/4."""
    assert 0 <= xlo <= xhi <= F(3, 4) and PI_LO / 4 > F(3, 4)
    return (cos_b(xlo)[0] + sin_b(xlo)[0], cos_b(xhi)[1] + sin_b(xhi)[1])


def w_deg(deg):
    lo, hi = rad_of_deg(deg)
    return w_bounds(lo, hi)


def f_gamma(w):                 # f_gamma as a function of w: w - gamma (w^2 - 1)
    return w - GAMMA * (w * w - 1)


print("== A. constants [CERT]")
check("pi enclosure 3.14159265358979 < pi < 3.14159265358980",
      F(314159265358979, 10 ** 14) < PI_LO < PI_HI < F(314159265358980, 10 ** 14))
# 1/64 rad > 0.895 deg  <=>  1/64 > 0.895*pi/180
check("1/64 rad > 0.895 deg (so #>0.895deg >= #>1/64rad)", F(1, 64) > rad_of_deg(F(895, 1000))[1])
check("1/64 rad < 0.89525 deg (the manuscript's '=0.89525' is a round-up)",
      F(1, 64) < rad_of_deg(F(89525, 100000))[0])
check("1/2 deg < 0.895 deg < 1/64 rad (so N_0 >= N_1/2 >= N_0.895 >= N_1/64)",
      rad_of_deg(F(1, 2))[1] < rad_of_deg(F(895, 1000))[0])
# FC1 -> 7.45 deg: all tilts <= 7.45deg gives cost >= 2+3/w(7.45deg) > L0
w745 = w_deg(F(149, 20))
check("2+3/w(7.45deg) > L0 (FIVE at L<=L0 forces max tilt > 7.45 deg)", 2 + 3 / w745[1] > L0,
      "lower bound %.9f" % float(2 + 3 / w745[1]))
# SC1 -> tilt bounds (cor:samecell), used to show SC1 makes FF1 redundant when N=2
check("2*gamma > 1 (f decreasing in w on [1,sqrt2])", 2 * GAMMA > 1)
check("2 f(6311/5000) - D = 2727731/31250000000 > 0",
      2 * f_gamma(F(6311, 5000)) - D == F(2727731, 31250000000))
check("w(18.19deg) <= 6311/5000 (so w>6311/5000 => tilt>18.19deg)", w_deg(F(1819, 100))[1] <= F(6311, 5000))
check("w(2.40deg) <= 1041/1000", w_deg(F(240, 100))[1] <= F(1041, 1000))
q = F(141421356, 10 ** 8)
check("q^2 < 2 (q = 1.41421356 < sqrt2)", q * q < 2)
check("f(1041/1000)+q-gamma-D = 571691/2500000000 > 0",
      f_gamma(F(1041, 1000)) + q - GAMMA - D == F(571691, 2500000000))
check("E1 bound: U < L0 used as L_B < L0 (E1 claim: U in (4.6755,4.6756)); 4.6756 = L0",
      F(46756, 10000) == L0)

print("== B. thm:threetilted instances, own replay of (C1)-(C3) [CERT]")


_cache = {}


def WB(r):
    if r not in _cache:
        _cache[r] = w_bounds(*r) if r[1] > 0 else (F(1), F(1))
    return _cache[r]


def SIN2(bhi):
    k = ("s2", bhi)
    if k not in _cache:
        _cache[k] = sin_b(2 * bhi)[1]
    return _cache[k]


def ff1_window(delta_rad, b_rad, sigma, bmin):
    """Return (ok, window, reasons) for the hypotheses of thm:threetilted.
    delta_rad, b_rad: rational enclosures (lo,hi) of delta and b (radians).
    sigma <= 1/w(delta) and bmin <= 1/w(b) are checked with upper enclosures of w.
    z = w(b)/2 - rho sin b cos b is replaced by the lower bound
    z_lo = w_lo(b)/2 - rho sin(2 b_hi)/2 (rho > 0; sin increasing on [0,pi/2]);
    the (C3) interval only grows with z, so (C3) with z_lo implies (C3) with z."""
    reasons = []
    wd = WB(delta_rad)
    wb = WB(b_rad)
    if not sigma * wd[1] <= 1:
        reasons.append("sigma > 1/w(delta)")
    if not bmin * wb[1] <= 1:
        reasons.append("bmin > 1/w(b)")
    if not sigma >= bmin:
        reasons.append("sigma < bmin")
    if not delta_rad[1] < b_rad[0]:
        reasons.append("delta >= b")
    if not 2 + sigma + 2 * bmin > L0:
        reasons.append("C1")
    rho = L0 - 4 * sigma
    if not (5 * sigma > L0 and rho > F(1, 2)):
        reasons.append("C2")
    assert rho > 0 and 2 * b_rad[1] <= 1
    z_lo = wb[0] / 2 - rho * SIN2(b_rad[1]) / 2
    plo = {2: 1 + bmin / 2, 3: 1 + 3 * bmin / 2, 4: 1 + 5 * bmin / 2}
    phi = {2: L0 - 1 - 5 * bmin / 2, 3: L0 - 1 - 3 * bmin / 2, 4: L0 - 1 - bmin / 2}
    lo = max([L0 - 1 - 3 * sigma] + [phi[k + 1] - z_lo - k * sigma for k in (1, 2, 3)])
    hi = min([sigma] + [plo[k + 1] + z_lo - k * sigma for k in (1, 2, 3)])
    if not lo < hi:
        reasons.append("C3")
    return (not reasons, hi - lo, reasons)


def best_instance(delta_rad, bdeg, grid=400):
    b_rad = rad_of_deg(bdeg)
    wd = WB(delta_rad)
    wb = WB(b_rad)
    smax = floor_to(1 / wd[1])
    bmin = floor_to(1 / wb[1])
    cands = [smax] + [floor_to(bmin + (smax - bmin) * F(i, grid)) for i in range(grid)]
    best = None
    for sg in cands:
        r = ff1_window(delta_rad, b_rad, sg, bmin)
        if best is None or r[1] > best[1][1]:
            best = (sg, r)
    return best, bmin


INST = [("delta=1/64 rad", (F(1, 64), F(1, 64)), F(80317, 10000)),
        ("delta=1/2 deg", rad_of_deg(F(1, 2)), F(81416, 10000)),
        ("delta=0", (F(0), F(0)), F(82892, 10000))]
for name, dr, bdeg in INST:
    (sg, (ok, win, why)), bmin = best_instance(dr, bdeg)
    check("thm:threetilted hypotheses hold at %s, b=%s deg" % (name, float(bdeg)), ok,
          "sigma=%s bmin=%s window=%.3e %s" % (sg, bmin, float(win), why))

print("== B0. general thm:threetilted beyond the recorded instances [CERT: hypotheses verified exactly]")
(sg, (ok, win, why)), bmin = best_instance(rad_of_deg(1), F(78, 10))
check("thm:threetilted hypotheses hold at delta=1 deg, b=7.8 deg", ok,
      "sigma=%s bmin=%s window=%.3e" % (sg, bmin, float(win)))

print("== G. FC1 alone implies M1 at L<=L0 [CERT]")
# If at most one tilt exceeds delta, every five-chain has >=2 interior tilts <= delta, so
# cost >= 2 + 2/w(delta) + 1/sqrt2 > 2 + 2/w_hi(delta) + q/2  (q < sqrt2, 1/sqrt2 = sqrt2/2).
for dname, drad in [("1/64 rad", (F(1, 64), F(1, 64))), ("0.92 deg", rad_of_deg(F(92, 100))),
                     ("0.924 deg", rad_of_deg(F(924, 1000)))]:
    lb = 2 + 2 / WB(drad)[1] + q / 2
    check("five-chain cost with at most one tilt > %s exceeds L0" % dname, lb > L0,
          "lower bound %.7f" % float(lb))

print("== B'. [LABELLED] grid search only (not a proof of failure): just above the thresholds")
for name, dr, bdeg in [("delta=1/64 rad", (F(1, 64), F(1, 64)), F(80318, 10000)),
                       ("delta=1/2 deg", rad_of_deg(F(1, 2)), F(81417, 10000)),
                       ("delta=0", (F(0), F(0)), F(82893, 10000))]:
    (sg, (ok, win, why)), bmin = best_instance(dr, bdeg)
    print("  info: %s b=%s deg: best grid window %.3e ok=%s" % (name, float(bdeg), float(win), ok))
print("== B''. [LABELLED] does the general theorem reach beyond the three recorded instances?")
for name, dr, bdeg in [("delta=1 deg", rad_of_deg(1), F(76, 10)),
                       ("delta=1 deg", rad_of_deg(1), F(78, 10)),
                       ("delta=0.9 deg", rad_of_deg(F(9, 10)), F(79, 10))]:
    (sg, (ok, win, why)), bmin = best_instance(dr, bdeg)
    print("  info: %s b=%s deg: certified=%s window=%.3e" % (name, float(bdeg), ok, float(win)))

print("== C. exactness of the repaired complement: exhaustive propositional check [CERT]")
# Levels of the largest tilt M: 0: M<=7.45, 1: (7.45,8], 2: (8,b1], 3: (b1,b2], 4: (b2,b3],
# 5: (b3,18.19], 6: M>18.19 deg, with b1=8.0317 < b2=8.1416 < b3=8.2892 < 18.19.
check("7.45 < 8 < b1 < b2 < b3 < 18.19 (degrees)",
      F(745, 100) < 8 < F(80317, 10000) < F(81416, 10000) < F(82892, 10000) < F(1819, 100))
# N=N_{1/64rad}, N895=N_{0.895deg}, N12=N_{1/2deg}, N0=N_0 with N<=N895<=N12<=N0 (part A).
# SC: 'f_a+f_b<=D' for the two squares of tilt >1/64 (meaningful when N=2);
# B240: both of those two have tilt > 2.40 deg.
# Proven implications used as constraints: SC => B240 and SC => M>18.19 (cor:samecell),
# FIVE => M>7.45 (part A).  Assignments violating them are skipped.
bad_equiv = bad_valid = 0
nonexact = []
count = 0
for N, N895, N12, N0 in product(range(18), repeat=4):
    if not (N <= N895 <= N12 <= N0):
        continue
    for lev, SC, B240, FIVE in product(range(7), (0, 1), (0, 1), (0, 1)):
        if SC and not (B240 and lev == 6):
            continue
        if FIVE and (lev == 0 or N < 2):     # part A and part G
            continue
        count += 1
        m745, m8, m1, m2, m3, m18 = lev >= 1, lev >= 2, lev >= 3, lev >= 4, lev >= 5, lev >= 6
        # conjunction of the named results (M1, FC1, SC1, three FF1 instances)
        R = (N >= 2 and FIVE and (N != 2 or SC) and (N > 3 or m1)
             and (N12 > 3 or m2) and (N0 > 3 or m3))
        # repaired complement
        Rep = FIVE and ((N == 2 and SC) or
                        (N == 3 and m1 and (N12 != 3 or m2) and (N0 != 3 or m3)) or
                        (N >= 4 and m745))
        # current manuscript text (tilt-level content, L<=L0)
        Ms = (N895 >= 2 and m745 and FIVE and (m8 or N895 >= 4)
              and (N895 != 2 or (B240 and m18)))
        if R != Rep:
            bad_equiv += 1
        if R and not Ms:
            bad_valid += 1
        if Ms and not R and len(nonexact) < 3:
            nonexact.append(dict(N=N, N895=N895, N12=N12, N0=N0, lev=lev, SC=SC))
check("repaired complement == conjunction of M1,FC1,SC1,FF1(3 instances) on all %d assignments" % count,
      bad_equiv == 0)
check("conjunction => current manuscript text (every stated condition valid)", bad_valid == 0)
check("current text strictly weaker (propositional level)", len(nonexact) > 0, str(nonexact[:2]))

print("== D. explicit tilt vectors: current text is not exact [CERT]")


def five_min_cost(ws):
    """min over ordered 5-tuples of distinct indices of
    sum 1/w + mu(end1)+mu(end2) = h(w_end1)+h(w_end2)+sum_interior 1/w, h=(w+1/w)/2
    (h increasing, 1/w decreasing on [1,sqrt2]: ends = two smallest, interior = three largest)."""
    v = sorted(ws)
    h = lambda w: (w + 1 / w) / 2
    return h(v[0]) + h(v[1]) + sum(1 / w for w in v[-3:])


# (D1) N=2: fifteen axis-parallel squares, w_a=11/10, w_b=27/20 (tilts exist: w in [1,sqrt2]).
wa, wb = F(11, 10), F(27, 20)
ws = [F(1)] * 15 + [wa, wb]
c1 = five_min_cost(ws)
check("D1: five-chain min cost <= L0", c1 <= L0, "cost=%s" % c1)
check("D1: tilts > 2.40 deg (w > w_hi(2.40deg)) and one > 18.19 deg and one > 7.45 deg",
      wa > w_deg(F(240, 100))[1] and wb > w_deg(F(1819, 100))[1] and wb > w745[1])
check("D1: exactly two tilts > 0.895 deg and > 1/64 rad (axis-parallel others)",
      wa > w_deg(F(895, 1000))[1] and wa > w_bounds(F(1, 64), F(1, 64))[1])
check("D1: f_a+f_b > D (excluded by SC1, left open by the current text)", f_gamma(wa) + f_gamma(wb) > D,
      "f_a+f_b-D=%s" % (f_gamma(wa) + f_gamma(wb) - D))
# (D2) N=3: fourteen axis-parallel squares and three of tilt exactly 8.02 deg.
w802 = w_deg(F(802, 100))
c2hi = 2 + 3 / w802[0]
check("D2: five-chain min cost <= L0 (upper bound)", c2hi <= L0, "cost<=%.6f" % float(c2hi))
check("D2: 8 < 8.02 <= 8.0317 deg: current text silent (max>8deg), FF1 instance excludes",
      8 < F(802, 100) <= F(80317, 10000))

# (D3) N=4, in the repaired class (c), but excluded by thm:threetilted at (1 deg, 7.8 deg):
# thirteen axis-parallel squares, one of tilt 0.95 deg, three of tilt 7.8 deg.
r095 = rad_of_deg(F(95, 100))
w78 = w_deg(F(78, 10))
check("D3: 1/64 rad < 0.95 deg <= 1 deg, so N_1/64 = 4 and N_1deg = 3",
      F(1, 64) < r095[0] and F(95, 100) <= 1)
check("D3: five-chain min cost 2+3/w(7.8deg) <= L0 and 7.8 > 7.45 (class (c) of the repair)",
      2 + 3 / w78[0] <= L0, "cost<=%.6f" % float(2 + 3 / w78[0]))
print("  => exactness holds only RELATIVE TO the recorded instances of cor:threetilted")

print("== E. negative control E1 [CERT at L=V; LABELLED at U]")
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 6))
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
raw = subprocess.run([GIT, "-C", ROOT, "show",
                      "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"],
                     capture_output=True, text=True, check=True).stdout
e1v = json.loads(raw)
LV = F(e1v["L"])
sq = [(F(t["x"]), F(t["y"]), F(t["cos"]), F(t["sin"])) for t in e1v["squares"]]
check("E1@V: L = V = L0 and 17 squares", LV == L0 and len(sq) == 17)
check("E1@V: every frame is exactly orthonormal (c^2+s^2=1)", all(c * c + s * s == 1 for _, _, c, s in sq))


def verts(x, y, c, s):
    return [(x + a * c / 2 - b * s / 2, y + a * s / 2 + b * c / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


P = [verts(*t) for t in sq]
check("E1@V: containment in [0,V]^2", all(0 <= p <= LV for Pv in P for v in Pv for p in v))
sep_ok = True
for i in range(17):
    for j in range(i + 1, 17):
        axes = [(sq[i][2], sq[i][3]), (-sq[i][3], sq[i][2]), (sq[j][2], sq[j][3]), (-sq[j][3], sq[j][2])]
        found = False
        for n in axes:
            pi_ = [n[0] * v[0] + n[1] * v[1] for v in P[i]]
            pj_ = [n[0] * v[0] + n[1] * v[1] for v in P[j]]
            if max(pi_) <= min(pj_) or max(pj_) <= min(pi_):
                found = True
                break
        sep_ok = sep_ok and found
check("E1@V: all 136 pairs have disjoint interiors (edge-normal separating axis)", sep_ok)
W = [abs(c) + abs(s) for _, _, c, s in sq]
w64 = w_bounds(F(1, 64), F(1, 64))
w12 = w_deg(F(1, 2))
undec = [w for w in W if w != 1 and (w64[0] < w <= w64[1] or w12[0] < w <= w12[1])]
N = sum(w > w64[1] for w in W)
N12 = sum(w > w12[1] for w in W)
N0 = sum(w > 1 for w in W)
check("E1@V: tilt classes decided (no w inside an enclosure)", not undec)
cost = five_min_cost(W)
check("E1@V: N=#tilt>1/64rad = 7 >= 4 (class (c)); N_1/2deg = N_0 = 7", N == 7 and N12 == 7 and N0 == 7)
check("E1@V: five-chain min cost <= V (class (c) condition)", cost <= LV, "cost=%.6f" % float(cost))
check("E1@V: max tilt > 7.45 deg", max(W) > w745[1])
check("E1@V: in repaired complement and satisfies current text (not excluded)",
      N >= 4 and cost <= LV and max(W) > w745[1])
e1 = json.load(open(os.path.join(ROOT, "archive/legacy_workspace/candidate_data.json")))
LU = F(e1["L"])
WU = [abs(F(t["cos"])) + abs(F(t["sin"])) for t in e1["squares"]]
print("  info [LABELLED, 60-digit decimals]: U=%.12f < L0: %s; #w>w(1/64)=%d; five-chain min cost=%.6f <= U: %s"
      % (float(LU), LU < L0, sum(w > w64[1] for w in WU), float(five_min_cost(WU)), five_min_cost(WU) <= LU))

print("== F. pair witness (frame (21/29,20/29)) [CERT]")
u = (F(21, 29), F(20, 29))
z1 = (F(4556719, 3364000), F(112277907, 33640000))
z2 = (L0 - z1[0], z1[1])
fr1 = (u[0], u[1])
fr2 = (u[0], -u[1])
Q1, Q2 = verts(z1[0], z1[1], *fr1), verts(z2[0], z2[1], *fr2)
check("PW: containment in [0,L0]^2", all(0 <= p <= L0 for Pv in (Q1, Q2) for v in Pv for p in v))
axes = [(fr1[0], fr1[1]), (-fr1[1], fr1[0]), (fr2[0], fr2[1]), (-fr2[1], fr2[0])]
gaps = []
for n in axes:
    a = [n[0] * v[0] + n[1] * v[1] for v in Q1]
    b = [n[0] * v[0] + n[1] * v[1] for v in Q2]
    gaps.append(max(min(b) - max(a), min(a) - max(b)))
check("PW: interiors disjoint (positive SAT gap)", max(gaps) > 0)
wpw = F(41, 29)
fpw = f_gamma(wpw)
C = [(k * S + DD, (k + 1) * S) for k in range(4)]


def bands(I):
    return [k for k, (a, b) in enumerate(C) if I[0] < b and I[1] > a]


A1 = (z1[0] - fpw / 2, z1[0] + fpw / 2)
A2 = (z2[0] - fpw / 2, z2[0] + fpw / 2)
A1p = (z1[1] - fpw / 2, z1[1] + fpw / 2)
check("PW: A_1 meets only C_1, A_2 meets only C_2", bands(A1) == [1] and bands(A2) == [2])
check("PW: A'_1 = A'_2 meets only C_3 (forces lambda == 3, see REPORT)", bands(A1p) == [3])
T1 = (max(A1[0], C[1][0]) - S, min(A1[1], C[1][1]) - S)
T2 = (max(A2[0], C[2][0]) - 2 * S, min(A2[1], C[2][1]) - 2 * S)
check("PW: phase intervals T_1 < T_2 inside I=(d,s)", DD <= T1[0] < T1[1] <= T2[0] < T2[1] <= S)
BB = [(j + GAMMA, F(j + 1)) for j in range(4)]


def rect_sep(Pv, fr, R):
    """closed square Pv and closed rectangle R=(x0,x1,y0,y1): True if some axis among
    (1,0),(0,1),u,v separates them weakly, hence the square's interior misses the open rectangle."""
    Rv = [(R[0], R[2]), (R[1], R[2]), (R[1], R[3]), (R[0], R[3])]
    for n in [(F(1), F(0)), (F(0), F(1)), (fr[0], fr[1]), (-fr[1], fr[0])]:
        a = [n[0] * v[0] + n[1] * v[1] for v in Pv]
        b = [n[0] * v[0] + n[1] * v[1] for v in Rv]
        if max(a) <= min(b) or max(b) <= min(a):
            return True
    return False


okr = True
nrect = 0
for Pv, fr, kj in ((Q1, fr1, 1), (Q2, fr2, 2)):
    for i in range(4):
        for j in range(4):
            if i != kj:
                nrect += 1
                okr = okr and rect_sep(Pv, fr, (C[i][0], C[i][1], BB[j][0], BB[j][1]))
            if j != 3:
                nrect += 1
                okr = okr and rect_sep(Pv, fr, (BB[i][0], BB[i][1], C[j][0], C[j][1]))
check("PW: each square avoids the 24 open rectangles C_k'xB (k'!=k_j) and BxC_l (l!=3)",
      okr and nrect == 48)
yl = F(59, 20)


def hchord(Pv, y):
    pts = []
    for a, b in zip(Pv, Pv[1:] + Pv[:1]):
        if a[1] != b[1] and min(a[1], b[1]) <= y <= max(a[1], b[1]):
            t = (y - a[1]) / (b[1] - a[1])
            pts.append(a[0] + t * (b[0] - a[0]))
    return max(pts) - min(pts)


tot = hchord(Q1, yl) + hchord(Q2, yl)
check("PW: y=59/20 in C_2 and interior to both y-projections",
      C[2][0] < yl < C[2][1] and all(min(v[1] for v in Q) < yl < max(v[1] for v in Q) for Q in (Q1, Q2)))
check("PW: chord sum at y=59/20 = 511433/400000 > gamma", tot == F(511433, 400000) and tot > GAMMA)

print()
print("ALL [CERT] CHECKS PASS" if not FAILS else "FAILURES: %s" % FAILS)
sys.exit(1 if FAILS else 0)
