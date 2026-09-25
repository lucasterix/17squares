"""adv_capdef.py -- non-author exact checks for capdef (B-015), adversary capdef-adv.
Independent of capdef_exact_v*.py: E is built by direct polynomial arithmetic (no interpolation),
own Sturm sequence, and F is evaluated at exact points by a boundary test dist(P,Q) = 1/2 (no piece
selection taken from the author).  Stdlib Fractions only, explicit raises, never run with -O.
"""
from fractions import Fraction as Fr
import json, sys


def need(cond, msg):
    if not cond:
        raise AssertionError(msg)


out = {}
# ---------------- A. stripcut constants (items 5-7) ----------------
V = Fr(11689, 2500)
need(2 * (V - 1) ** 2 < Fr(26, 5) ** 2, "D < 26/5")
need(Fr(99, 140) ** 2 > Fr(1, 2), "99/140 > 1/sqrt2")
need(Fr(99, 140) + Fr(26, 5) * Fr(1, 22) < Fr(189, 200), "width < 189/200")
one_minus = 1 - Fr(189, 200) ** 2
need(one_minus == Fr(4279, 40000), "1-w^2")
# 16 sqrt(4279/40000) > 26/5  <=>  256*4279/40000 > (26/5)^2
need(256 * one_minus > Fr(26, 5) ** 2, "16 sqrt(1-w^2) > 26/5")
out["stripcut_constants"] = {"2(V-1)^2": str(2 * (V - 1) ** 2), "slack_width": str(Fr(189, 200) - Fr(99, 140) - Fr(13, 55)),
                             "256(1-w^2)-(26/5)^2": str(256 * one_minus - Fr(26, 5) ** 2)}

# ---------------- B. polynomial arithmetic ----------------
def padd(a, b):
    n = max(len(a), len(b)); r = [Fr(0)] * n
    for i, x in enumerate(a): r[i] += x
    for i, x in enumerate(b): r[i] += x
    while len(r) > 1 and r[-1] == 0: r.pop()
    return r
def pneg(a): return [-x for x in a]
def psub(a, b): return padd(a, pneg(b))
def pmul(a, b):
    r = [Fr(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] += x * y
    while len(r) > 1 and r[-1] == 0: r.pop()
    return r
def psc(a, k): return [x * k for x in a]
def pev(a, x):
    v = Fr(0)
    for c in reversed(a): v = v * x + c
    return v

Dp = [Fr(1), Fr(0), Fr(1)]      # 1 + t^2
Cp = [Fr(1), Fr(0), Fr(-1)]     # (1 - t^2) = c*D
Sp = [Fr(0), Fr(2)]             # 2t = s*D
# D^2 a0 = (C-S)(D-C);  D^2 a1 = (D-C)D + (C-S)S;  D^2 (c - cs + s^2) = C D - C S + S^2
a0D2 = pmul(psub(Cp, Sp), psub(Dp, Cp))
a1D2 = padd(pmul(psub(Dp, Cp), Dp), pmul(psub(Cp, Sp), Sp))
kD2 = padd(psub(pmul(Cp, Dp), pmul(Cp, Sp)), pmul(Sp, Sp))
diffD2 = psub(psc(pmul(Cp, Dp), Fr(1, 8)), a0D2)            # D^2 (c/8 - a0)
term1 = psc(pmul(pmul(pmul(Cp, kD2), diffD2), Dp), 4)       # D^6 * 4c(...)(c/8-a0)
term2 = pmul(pmul(a1D2, a1D2), pmul(Sp, padd(Dp, Sp)))      # D^6 * a1^2 s(1+s)
E = psub(term1, term2)
author = ["1/2", "-1", "-6", "25", "-115/2", "66", "76", "-82", "99/2", "-1", "-70", "-7", "15/2"]
need([str(x) for x in E] == author, "E coefficients differ from author's")
out["E_coeffs_match_author"] = True

# direct evaluation of E at exact points from c,s (definition in CAPDEF_v2 s.3), several t
def E_direct(t):
    D = 1 + t * t; c = (1 - t * t) / D; s = 2 * t / D
    a0 = (c - s) * (1 - c); a1 = (1 - c) + (c - s) * s
    a2 = -c * (c - c * s + s * s) / (s * (1 + s))
    val = s * (1 + s) * (4 * (-a2) * (c / 8 - a0) - a1 * a1)
    return val * D ** 6, (c / 8 - a0 - a1 * a1 / (4 * (-a2)))
for t in [Fr(1, 10), Fr(2, 7), Fr(1, 3), Fr(2, 5), Fr(5, 12)]:
    ev, margin = E_direct(t)
    need(ev == pev(E, t), "E direct mismatch at %s" % t)
    need(margin > 0, "quadratic bound fails at %s" % t)

# own Sturm count on [0, 5/12]
def pderiv(a): return [a[i] * i for i in range(1, len(a))] or [Fr(0)]
def prem(a, b):
    a = a[:]
    while len(a) >= len(b) and any(x != 0 for x in a):
        k = a[-1] / b[-1]; sh = len(a) - len(b)
        for i, y in enumerate(b): a[i + sh] -= k * y
        a.pop()
        while len(a) > 1 and a[-1] == 0: a.pop()
    return a
seq = [E, pderiv(E)]
while True:
    r = prem(seq[-2], seq[-1])
    if all(x == 0 for x in r): break
    seq.append(pneg(r))
need(len(seq[-1]) == 1, "E not squarefree (gcd nonconstant)")
def var(x):
    vals = [pev(p, x) for p in seq]; vals = [v for v in vals if v != 0]
    return sum(1 for i in range(len(vals) - 1) if (vals[i] > 0) != (vals[i + 1] > 0))
lo, hi = Fr(0), Fr(5, 12)
need(hi * hi + 2 * hi - 1 > 0, "5/12 > sqrt2-1")
nroot = var(lo) - var(hi)
need(nroot == 0 and pev(E, lo) > 0 and pev(E, hi) > 0, "E root in [0,5/12]")
out["E_sturm_roots_[0,5/12]"] = nroot
out["E_min_sample"] = str(min(pev(E, Fr(k, 120)) for k in range(0, 51)))

# ---------------- C. exact F at points: boundary test, no author piece selection ----------------
def dist2Q(x, y):
    dx = max(abs(x) - Fr(1, 2), Fr(0)); dy = max(abs(y) - Fr(1, 2), Fr(0))
    return dx * dx + dy * dy
def on_bdR(c, s, off, tpar):
    x = off * c - tpar * s; y = off * s + tpar * c
    return dist2Q(x, y) == Fr(1, 4)
def point(t, m):
    D = 1 + t * t; c = (1 - t * t) / D; s = 2 * t / D
    y = m / (1 + m * m); b = (1 - m * m) / (2 * (1 + m * m))
    need(y * y + b * b == Fr(1, 4), "circle")
    u0 = (c - s) / 2; u1 = (c + s) / 2; h = u0 + y
    need(u0 < h < u1 and 2 * h * h < 1, "region II")
    need(h**2 < 1, "foot interior")
    tp = (1 - h * s) / c; tm = u1 + b
    need(tp > 0 and tm > 0, "positive side of interior foot")
    exact_p = on_bdR(c, s, h, tp); exact_m = on_bdR(c, s, -h, tm)
    need(exact_p and exact_m, "candidate ends not on boundary of R at t=%s m=%s" % (t, m))
    AQ = (u1 - h) ** 2 / (2 * c * s)
    F = Fr(1, 2) - AQ - h * (tp + tm) / 2
    FM = h * (Fr(1, 2) + y * s - c * b) / (2 * c) - y * y / (2 * c * s)
    S = 2 * y; C = 2 * b
    G = (c - s + S) * (1 - c * C + s * S) - S * S / s
    need(8 * c * FM == G, "8cF_M = G")
    main = (h >= s - c / 2) and (y <= c / 2)
    rec = {"t": str(t), "m": str(m), "h": str(h), "F": str(F), "F_float": float(F), "main_case": main}
    if main:
        a0 = (c - s) * (1 - c); a1 = (1 - c) + (c - s) * s; a2 = -c * (c - c * s + s * s) / (s * (1 + s))
        need(G <= a0 + a1 * S + a2 * S * S, "quadratic majorant fails")
        need(F <= FM and F < Fr(1, 64), "F bound")
    return rec, c, s, y, b, h, AQ, F
pts = []
for (t, m) in [(Fr(2, 7), Fr(1, 20)), (Fr(2, 7), Fr(1, 7)), (Fr(2, 7), Fr(1, 4)), (Fr(1, 3), Fr(1, 5)),
               (Fr(1, 3), Fr(1, 3)), (Fr(1, 5), Fr(1, 4)), (Fr(2, 5), Fr(2, 5)), (Fr(1, 10), Fr(1, 9))]:
    rec = point(t, m)[0]; pts.append(rec)
out["exact_points"] = pts

# ---------------- D. one-shift obstruction at t=2/7, y=20/401 ----------------
rec, c, s, y, b, h, AQ, F = point(Fr(2, 7), Fr(1, 20))
need((c, s, y, b, h) == (Fr(45, 53), Fr(28, 53), Fr(20, 401), Fr(399, 802), Fr(8937, 42506)), "point data")
PhiA = Fr(1, 2) - AQ - (h / 2) * (1 / c + 2 * b)
need(F == Fr(108417431, 10738290780) and PhiA == Fr(88272091, 5369145390), "author values")
need(PhiA > Fr(1, 64) > F, "obstruction")
# rho = y is the best single shift here: on [h-u1, y] g'(rho) >= 1/(cs) - 2y/b > 0; on [y, h+u0] g decreasing
need(1 / (c * s) - 2 * y / b > 0, "g' positive below y")
out["obstruction"] = {"F": str(F), "PhiA": str(PhiA), "1/(cs)-2y/b": str(1 / (c * s) - 2 * y / b)}

# ---------------- E. v1 identities (spot check at exact t) ----------------
for t in [Fr(1, 7), Fr(1, 3), Fr(2, 5)]:
    D = 1 + t * t; c = (1 - t * t) / D; s = 2 * t / D
    p1 = 31 * t**4 + 64 * t**3 - 32 * t**2 + 1
    need(Fr(1, 64) - (c - s) * (1 - c) / (4 * c) == p1 / (64 * (1 - t**4)), "p1 identity")
p1 = [Fr(1), Fr(0), Fr(-32), Fr(64), Fr(31)]
sq = [p1, pderiv(p1)]
while True:
    r = prem(sq[-2], sq[-1])
    if all(x == 0 for x in r): break
    sq.append(pneg(r))
def var1(x):
    vals = [v for v in (pev(p, x) for p in sq) if v != 0]
    return sum(1 for i in range(len(vals) - 1) if (vals[i] > 0) != (vals[i + 1] > 0))
need(var1(Fr(0)) - var1(Fr(1)) == 0 and pev(p1, Fr(0)) > 0, "p1 root in [0,1]")
out["p1_sturm_roots_[0,1]"] = 0
# y > 1/2 occurs in region II (relevant to the P1 plan): t = 2/5, h just below u1
t = Fr(2, 5); D = 1 + t * t; c = (1 - t * t) / D; s = 2 * t / D
yy = s - Fr(1, 100)
need(yy > Fr(1, 2) and yy > c / 2 and (c - s) / 2 + yy < (c + s) / 2, "P1 contains y > 1/2")
out["P1_has_y_gt_half_example"] = {"t": str(t), "y": str(yy)}
out["status"] = "PASS"
json.dump(out, sys.stdout, indent=1); sys.stdout.write("\n")
