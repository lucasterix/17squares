#!/usr/bin/env python3
"""Resolver check for verify-manuscript-repairs item M4 + f1 (sec:complement).

Own kernel, written from scratch; imports nothing from producer/auditor/resolver code.
Every [CERT] line is a comparison of exact rationals (fractions.Fraction).
Enclosure directions:
  * pi: Machin pi = 16 atan(1/5) - 4 atan(1/239); atan(x), 0<x<=1, is an alternating series
    with decreasing terms, so consecutive partial sums bracket it.
  * sin r, cos r for rational 0<r<=1: alternating Taylor series with decreasing terms,
    consecutive partial sums bracket the value.
  * For t in [t_lo, t_hi] subset [0, pi/4]: w = cos+sin and sin*cos are increasing, so
    w(t) in [w_lo(t_lo), w_hi(t_hi)] and sin t cos t in [sc_lo(t_lo), sc_hi(t_hi)].
  * rd/ru round a rational down/up to denominator 10^K; lower bounds use rd, upper bounds ru.
Floats appear only in lines labelled [INFO] (display) and are never used in a decision.
Replay: /opt/homebrew/bin/python3 resolve_check.py   (run from this directory or any directory)
"""
import json, os, sys, math
from fractions import Fraction as F
from math import floor, ceil

K = 40
SC = 10 ** K
def rd(x): return F((x.numerator * SC) // x.denominator, SC)
def ru(x): return F(-((-x.numerator * SC) // x.denominator), SC)

NPASS = 0; NFAIL = 0
def cert(name, ok, info=""):
    global NPASS, NFAIL
    if ok: NPASS += 1
    else: NFAIL += 1
    print(("[CERT] PASS " if ok else "[CERT] FAIL ") + name + ((" | " + info) if info else ""))

def fl(x, d=10): return format(float(x), '.%dg' % d)

# ---------- pi ----------
def atan_br(x, nterms):
    assert 0 < x <= 1 and nterms % 2 == 0
    s = F(0); parts = []
    for k in range(nterms):
        t = x ** (2 * k + 1) / (2 * k + 1)
        s = s + t if k % 2 == 0 else s - t
        parts.append(s)
    return parts[-1], parts[-2]   # (lo: last term subtracted, hi: previous partial sum)
a5lo, a5hi = atan_br(F(1, 5), 40)
a239lo, a239hi = atan_br(F(1, 239), 12)
PI_LO = rd(16 * a5lo - 4 * a239hi)
PI_HI = ru(16 * a5hi - 4 * a239lo)
cert("pi enclosure width < 1e-35 and 3.14159265358979 < pi < 3.14159265358980",
     PI_HI - PI_LO < F(1, 10 ** 35) and F(314159265358979, 10 ** 14) < PI_LO and PI_HI < F(314159265358980, 10 ** 14))

# ---------- sin, cos at a rational point ----------
def sin_br(r, n=30):
    if r == 0: return F(0), F(0)
    assert 0 < r <= 1
    s = F(0); parts = []
    fact = 1
    for k in range(n):
        if k > 0: fact *= (2 * k) * (2 * k + 1)
        t = r ** (2 * k + 1) / fact
        s = s + t if k % 2 == 0 else s - t
        parts.append(s)
    lo, hi = (parts[-1], parts[-2]) if (n - 1) % 2 == 1 else (parts[-2], parts[-1])
    return rd(lo), ru(hi)
def cos_br(r, n=30):
    if r == 0: return F(1), F(1)
    assert 0 < r <= 1
    s = F(0); parts = []
    fact = 1
    for k in range(n):
        if k > 0: fact *= (2 * k - 1) * (2 * k)
        t = r ** (2 * k) / fact
        s = s + t if k % 2 == 0 else s - t
        parts.append(s)
    lo, hi = (parts[-1], parts[-2]) if (n - 1) % 2 == 1 else (parts[-2], parts[-1])
    return rd(lo), ru(hi)

class Ang:
    """An angle t in [lo, hi] (radians), 0 <= lo <= hi <= 1 < pi/4? (checked: hi < 0.7854)."""
    def __init__(self, lo, hi, name):
        self.lo, self.hi, self.name = rd(lo), ru(hi), name
        assert 0 <= self.lo <= self.hi and self.hi < F(7853, 10000)   # < pi/4
    def w_lo(self):
        c, _ = cos_br(self.lo); s, _ = sin_br(self.lo); return c + s
    def w_hi(self):
        _, c = cos_br(self.hi); _, s = sin_br(self.hi); return c + s
    def sc_lo(self):
        c, _ = cos_br(self.lo); s, _ = sin_br(self.lo); return c * s
    def sc_hi(self):
        _, c = cos_br(self.hi); _, s = sin_br(self.hi); return c * s
def deg(d): d = F(d); return Ang(d * PI_LO / 180, d * PI_HI / 180, "%s deg" % d)
def rad(r): r = F(r); return Ang(r, r, "%s rad" % r)

L0 = F(11689, 2500)
GAMMA = L0 - 4
D = F(34457, 20000)
cert("gamma = L0-4 = 1689/2500 and D = s+d with s=3937/4000, d=L0-4s",
     GAMMA == F(1689, 2500) and D == F(3937, 4000) + (L0 - 4 * F(3937, 4000)))

# ---------- A. unit/threshold comparisons ----------
print("\n== A. elementary comparisons ==")
cert("pi/360 < 1/64 (so N_0 >= N_{pi/360} >= N_{1/64})", PI_HI / 360 < F(1, 64))
cert("1/64 rad > 0.895 deg", F(1, 64) > F(895, 1000) * PI_HI / 180)
cert("0.924 deg > 1/64 rad", F(924, 1000) * PI_LO / 180 > F(1, 64))
cert("0.95 deg > 1/64 rad (witness tilt counts in N)", F(95, 100) * PI_LO / 180 > F(1, 64))
cert("18.19 deg > 8.289 deg (trivial)", F(1819, 100) > F(8289, 1000))

# ---------- B. thm:threetilted hypotheses (C1)-(C3) ----------
print("\n== B. thm:threetilted (C1)-(C3), sigma = rd(1/w_hi(delta)), b_min = rd(1/w_hi(b)), z replaced by z_lo <= z ==")
def threetilted(delta, b, L=L0):
    if delta == "zero":
        sigma = F(1); dname = "0"
    else:
        sigma = rd(1 / delta.w_hi()); dname = delta.name
    bmin = rd(1 / b.w_hi())
    rho = L - 4 * sigma
    ok_basic = sigma >= bmin and b.hi < F(7853, 10000)
    if delta != "zero": ok_basic = ok_basic and delta.hi < b.lo
    C1 = 2 + sigma + 2 * bmin > L
    C2 = 5 * sigma > L and rho > F(1, 2)
    zlo = b.w_lo() / 2 - rho * b.sc_hi()
    plo = [None, None, 1 + F(1, 2) * bmin, 1 + F(3, 2) * bmin, 1 + F(5, 2) * bmin]
    phi = [None, None, L - 1 - F(5, 2) * bmin, L - 1 - F(3, 2) * bmin, L - 1 - F(1, 2) * bmin]
    lower = max([L - 1 - 3 * sigma] + [phi[k + 1] - zlo - k * sigma for k in (1, 2, 3)])
    upper = min([sigma] + [plo[k + 1] + zlo - k * sigma for k in (1, 2, 3)])
    W = upper - lower
    return dict(ok=ok_basic and C1 and C2 and W > 0, basic=ok_basic, C1=C1, C2=C2, W=W,
                sigma=sigma, bmin=bmin, rho=rho, dname=dname)

def report_tt(label, delta, b, expect=True):
    r = threetilted(delta, b)
    info = "delta=%s b=%s: basic=%s C1=%s C2=%s window>=%s" % (r['dname'], b.name, r['basic'], r['C1'], r['C2'], fl(r['W'], 4))
    if expect:
        cert(label, r['ok'], info)
    else:
        print("[INFO] control " + label + " conservative check " + ("passes" if r['ok'] else "does not pass") + " | " + info)
    return r

report_tt("cor:threetilted instance (1/64 rad, 8.031 deg)", rad(F(1, 64)), deg(F(8031, 1000)))
report_tt("cor:threetilted instance (pi/360, 8.141 deg)", deg(F(1, 2)), deg(F(8141, 1000)))
report_tt("cor:threetilted instance (0, 8.289 deg)", "zero", deg(F(8289, 1000)))
report_tt("f1 constant (1/64 rad, 8.0317 deg)", rad(F(1, 64)), deg(F(80317, 10000)))
report_tt("f1 constant (pi/360, 8.1416 deg)", deg(F(1, 2)), deg(F(81416, 10000)))
report_tt("f1 constant (0, 8.2892 deg)", "zero", deg(F(82892, 10000)))
report_tt("extra instance (1 deg, 7.8 deg)", deg(1), deg(F(78, 10)))
report_tt("cor:threetilted example (1/64 rad, 8 deg)", rad(F(1, 64)), deg(8))
report_tt("M8 value (1/64 rad, 8.03 deg)", rad(F(1, 64)), deg(F(803, 100)))
# discrimination controls (information only; failure of a conservative check proves nothing)
report_tt("(1/64 rad, 8.2 deg) [manuscript negative control]", rad(F(1, 64)), deg(F(82, 10)), expect=False)
report_tt("(pi/360, 8.4 deg) [manuscript negative control]", deg(F(1, 2)), deg(F(84, 10)), expect=False)
report_tt("(3 deg, 8 deg) [manuscript negative control]", deg(3), deg(8), expect=False)
report_tt("(1/64 rad, 8.0318 deg) [just above f1 constant]", rad(F(1, 64)), deg(F(80318, 10000)), expect=False)

# ---------- C. five-chain consequences ----------
print("\n== C. five-chain consequences ==")
t745 = deg(F(149, 20))
v = 2 + 3 / t745.w_hi()
cert("cor:sevenfortyfive: 2+3/w(7.45 deg) > L0", v > L0, "lower bound %s, margin %s" % (fl(v), fl(v - L0, 4)))
SQ2_HI = F(14142135623730951, 10 ** 16)
cert("sqrt2 upper enclosure: SQ2_HI^2 >= 2", SQ2_HI ** 2 >= 2)
t924 = deg(F(924, 1000))
fc = 2 + 2 / t924.w_hi() + 1 / SQ2_HI
cert("FC1TWO: 2+2/w(0.924 deg)+1/sqrt2 > L0", fc > L0, "lower bound %s, margin %s" % (fl(fc), fl(fc - L0, 4)))
cert("FC1TWO bound uses 1/sqrt2 <= 1/w(d): 2/w+1/sqrt2 <= 3/w at d=0.924 deg (all-small chains cost more)",
     1 / SQ2_HI <= 1 / t924.w_hi())
# witness that the (1 deg, 7.8 deg) instance cuts into class (c) as described
t78 = deg(F(78, 10))
cw = 2 + 3 / t78.w_lo()
cert("witness profile (13x0, 0.95 deg, 3x7.8 deg): cost(0,7.8,7.8,7.8,0) <= L0, so (i) holds at L=L0",
     cw <= L0, "upper bound %s" % fl(cw))
cert("witness profile: N_{1/64}=4 (>=4: class (c)), N_{1 deg}=3, max tilt 7.8 deg <= b=7.8 deg",
     F(95, 100) * PI_LO / 180 > F(1, 64) and F(95, 100) <= 1)

# ---------- D. cor:samecell / (iv) ----------
print("\n== D. cor:samecell arithmetic and degree conversions ==")
def f(w): return w - GAMMA * (w * w - 1)
cert("f decreasing on [1,sqrt2]: f'(w)=1-2 gamma w <= 1-2 gamma < 0", 1 - 2 * GAMMA < 0)
Q = F(141421356, 10 ** 8)
cert("q = 1.41421356 < sqrt2", Q * Q < 2)
cert("identity f(1041/1000)+q-gamma = D + 571691/2500000000", f(F(1041, 1000)) + Q - GAMMA == D + F(571691, 2500000000))
cert("identity 2 f(6311/5000) = D + 2727731/31250000000", 2 * f(F(6311, 5000)) == D + F(2727731, 31250000000))
cert("hence N=2 and f1+f2<=D give some w > 6311/5000 (2f(6311/5000) > D)", 2 * f(F(6311, 5000)) > D)
t240 = deg(F(240, 100)); t1819 = deg(F(1819, 100))
cert("w(2.40 deg) < 1041/1000, so w > 1041/1000 implies tilt > 2.40 deg", t240.w_hi() < F(1041, 1000),
     "w_hi=%s" % fl(t240.w_hi(), 12))
cert("w(18.19 deg) < 6311/5000, so w > 6311/5000 implies tilt > 18.19 deg", t1819.w_hi() < F(6311, 5000),
     "w_hi=%s" % fl(t1819.w_hi(), 12))
cert("w(2.4001 deg) > 1041/1000 (threshold 2.4000..., so '2.40' is not rounded up)", deg(F(24001, 10000)).w_lo() > F(1041, 1000))
cert("w(18.1904 deg) > 6311/5000 (threshold 18.1903...)", deg(F(181904, 10000)).w_lo() > F(6311, 5000))

# ---------- E. propositional check of the equivalence ----------
print("\n== E. mechanical check of (i)-(iv) <=> (i) & [(a)|(b)|(c)] over abstract states ==")
# State: N=N_{1/64} in 0..17; m1 = #tilts in (pi/360, 1/64]; m0 = #tilts in (0, pi/360]; with N+m1+m0 <= 17.
# M = band of the largest tilt: 0:<=7.45, 1:(7.45,8.031], 2:(8.031,8.141], 3:(8.141,8.289], 4:(8.289,18.19], 5:>18.19.
# FIVE = (i). FIVE implies M>=1 (cor:sevenfortyfive) -- used as a consistency constraint.
# SC = [f1+f2 <= D] (only meaningful if N=2); SC implies M = 5 (part D). If N=2, M>=1 forces the big band
# to come from the two tilted squares, consistent with tilts <= 1/64 elsewhere.
bad = 0; states = 0
for N in range(18):
    for m1 in range(18 - N):
        for m0 in range(18 - N - m1):
            for M in range(6):
                for FIVE in (False, True):
                    if FIVE and M == 0: continue
                    if N == 0 and M > 0: continue       # a tilt > 7.45 deg is > 1/64 rad
                    for SCf in ((False, True) if N == 2 else (None,)):
                        if SCf and M != 5: continue
                        states += 1
                        Npi = N + m1; N0 = N + m1 + m0
                        ii = N >= 2
                        iii = ((N > 3) or M >= 2) and ((Npi > 3) or M >= 3) and ((N0 > 3) or M >= 4)
                        iv = (N != 2) or SCf
                        lhs = FIVE and ii and iii and iv
                        a = N == 2 and SCf
                        b = N == 3 and M >= 2 and (m1 > 0 or M >= 3) and (m1 + m0 > 0 or M >= 4)
                        c = N >= 4
                        rhs = FIVE and (a or b or c)
                        if lhs != rhs: bad += 1
cert("equivalence holds on all %d consistent abstract states" % states, bad == 0, "mismatches=%d" % bad)

# ---------- F. E1 negative control ----------
print("\n== F. E1 negative control (candidate_data.json, 60-digit decimals read as exact rationals) ==")
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.abspath(os.path.join(here, "..", "..", "..", "..", "..", ".."))
e1 = json.load(open(os.path.join(root, "archive", "legacy_workspace", "candidate_data.json")))
LU = F(e1["L"])
cert("E1 side U < L0 (so E1 is an actual packing inside the scope L <= L0)", LU < L0, "U=%s" % fl(LU, 15))
ws = []; zero = 0; big = 0; tilts_deg = []
for sq in e1["squares"]:
    c = abs(F(sq["cos"])); s = abs(F(sq["sin"]))
    if c == 0 or s == 0: zero += 1
    lo_, hi_ = min(c, s), max(c, s)
    # tilt > 1/64 iff lo/hi > tan(1/64); tan(1/64) < 2/64 since tan x <= 2x on [0, 1]
    if lo_ > 0 and lo_ / hi_ > F(2, 64): big += 1
    ws.append(c + s)
    tilts_deg.append(round(math.degrees(math.atan2(float(lo_), float(hi_))), 3))
cert("E1: exactly ten squares with exact zero tilt (sin or cos exactly 0)", zero == 10, "zero-tilt count=%d" % zero)
cert("E1: seven squares with tilt > 1/64 rad, so N=7 and E1 is in class (c)", big == 7)
print("[INFO] E1 tilts (float, display only):", sorted(tilts_deg))
ws.sort()
def endc(w): return (w + 1 / w) / 2
mincost = endc(ws[0]) + endc(ws[1]) + 1 / ws[-1] + 1 / ws[-2] + 1 / ws[-3]
cert("E1: smallest five-tilt cost (ends = two smallest w, interior = three largest w) <= U",
     mincost <= LU, "cost=%s (exchange argument in REPORT)" % fl(mincost, 7))
cert("E1 max tilt > 7.8 deg (not excluded by the (1 deg, 7.8 deg) instance)", ws[-1] > deg(F(78, 10)).w_hi())

# ---------- G. Team B exact rational E1 at L = V (copy of git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json) ----------
print("\n== G. exact rational E1 at L = V: admissibility re-checked here, then classified ==")
eb = json.load(open(os.path.join(here, "e1_rational_at_V.49d4f23.json")))
LV = F(eb["L"])
cert("rational E1 side equals L0 = V", LV == L0)
sqs = []
for q in eb["squares"]:
    x, y, c, s = F(q["x"]), F(q["y"]), F(q["cos"]), F(q["sin"])
    sqs.append((x, y, c, s))
cert("all 17 frames exact: cos^2+sin^2 = 1", len(sqs) == 17 and all(c * c + s * s == 1 for (_, _, c, s) in sqs))
def verts(x, y, c, s):
    h = F(1, 2)
    return [(x + e1_ * h * c - e2_ * h * s, y + e1_ * h * s + e2_ * h * c) for e1_ in (1, -1) for e2_ in (1, -1)]
V_ = [verts(*q) for q in sqs]
cert("containment: every vertex in [0,V]^2", all(0 <= px <= LV and 0 <= py <= LV for vs in V_ for (px, py) in vs))
def sep(i, j):
    for (x, y, c, s) in (sqs[i], sqs[j]):
        for n in ((c, s), (-s, c)):
            pi_ = [n[0] * px + n[1] * py for (px, py) in V_[i]]
            pj_ = [n[0] * px + n[1] * py for (px, py) in V_[j]]
            if max(pi_) <= min(pj_) or max(pj_) <= min(pi_): return True
    return False
nsep = sum(1 for i in range(17) for j in range(i + 1, 17) if sep(i, j))
cert("disjoint interiors: all 136 pairs have an edge-normal separating axis (closed contact allowed)", nsep == 136, "separated=%d" % nsep)
zb = sum(1 for (_, _, c, s) in sqs if c == 0 or s == 0)
bb = sum(1 for (_, _, c, s) in sqs if c != 0 and s != 0 and min(abs(c), abs(s)) / max(abs(c), abs(s)) > F(2, 64))
cert("rational E1: ten axis-parallel, seven with tilt > 1/64 rad: N=7, class (c)", zb == 10 and bb == 7)
wb = sorted(abs(c) + abs(s) for (_, _, c, s) in sqs)
mcb = endc(wb[0]) + endc(wb[1]) + 1 / wb[-1] + 1 / wb[-2] + 1 / wb[-3]
cert("rational E1: smallest five-tilt cost <= V, so (i) holds (as it must for an actual packing)", mcb <= LV, "cost=%s" % fl(mcb, 7))
cert("rational E1: max tilt > 7.8 deg, so the (1 deg, 7.8 deg) instance does not exclude it", wb[-1] > deg(F(78, 10)).w_hi())
print("[INFO] rational E1 tilts (float, display only):", sorted(round(math.degrees(math.atan2(float(min(abs(c),abs(s))), float(max(abs(c),abs(s))))), 3) for (_, _, c, s) in sqs))

print("\nSUMMARY: %d PASS, %d FAIL" % (NPASS, NFAIL))
print("ALL [CERT] CHECKS PASS" if NFAIL == 0 else "SOME [CERT] CHECKS FAIL")
