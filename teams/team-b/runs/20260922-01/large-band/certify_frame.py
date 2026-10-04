"""Exact certificate for TEAM-B-R01-FRAME (FRAME_THEOREM.tex).

Python 3.12 standard library, fractions.Fraction only.  Do not run with -O.
Replay:  python teams/team-b/runs/20260922-01/large-band/certify_frame.py
Expected last line:  ALL CHECKS PASS

Part A  (the theorem's numerical inequality)
  h = 49/80, V = 11689/2500.  With gamma(h) = (h/2)(1-h*sqrt2)(sqrt2-sqrt(1-h^2))
  checks   2hV - 2h^2 - 4*gamma(h) > V^2 - 17   using rational enclosures
  sqrt2 in [r1,r2], sqrt(1-h^2) = sqrt(3999)/80 >= r3/80, plus side conditions.
Part B  (independent exact spot check of Lemma 6's closed form and of its
  maximiser) at Pythagorean angles (sin, cos rational) by exact polygon
  clipping in Fractions: the corner excess computed from polygons equals the
  closed form G(u,t) and never exceeds G(h,h) = g(theta) <= gamma(h).
Part C  (negative control) E1 from archive/legacy_workspace/candidate_data.json
  satisfies the theorem's conclusion (some square meeting the frame has
  sin(fold tilt) < h), so the theorem does not contradict E1.
"""
from fractions import Fraction as F
import json, os, sys

h = F(49, 80)
V = F(11689, 2500)

def check(cond, msg):
    if not cond:
        print("FAIL:", msg)
        sys.exit(1)
    print("ok  ", msg)

# ---------------- Part A ----------------
r1 = F(14142, 10000)      # lower bound for sqrt 2
r2 = F(14143, 10000)      # upper bound for sqrt 2
r3 = F(6323, 100)         # lower bound for sqrt 3999 (63.2376...)
check(r1 * r1 <= 2 <= r2 * r2, "sqrt2 enclosure [1.4142, 1.4143]")
check(r3 * r3 <= 3999, "sqrt3999 >= 63.23")
check(1 - h * h == F(3999, 6400), "1 - h^2 = 3999/80^2")
check(2 * h * h <= 1, "h <= 1/sqrt2 (h^2 <= 1/2)")
f1 = 1 - h * r1           # >= 1 - h*sqrt2 >= 0
f2 = r2 - r3 / 80         # >= sqrt2 - sqrt(1-h^2) >= 0
check(1 - h * r2 >= 0, "1 - h*sqrt2 >= 0 (checked with upper bound of sqrt2)")
check(f1 >= 0 and f2 >= 0, "both factor bounds nonnegative")
gamma_up = h / 2 * f1 * f2
print("     gamma(h) <= %.8f" % float(gamma_up))
lhs = 2 * h * V - 2 * h * h - 4 * gamma_up
rhs = V * V - 17
print("     2hV - 2h^2 - 4gamma >= %.8f ; V^2 - 17 = %.8f ; margin %.8f"
      % (float(lhs), float(rhs), float(lhs - rhs)))
check(lhs > rhs, "frame waste lower bound exceeds total waste V^2-17")
# side condition: every packing has L^2 >= 17; need L > 2h + sqrt2 so that no
# square (diameter sqrt2) meets two opposite strips or two corner points.
check(17 > (2 * h + r2) ** 2, "sqrt17 > 2h + sqrt2")
# monotonicity of Phi(L) = L^2 - 2hL + 2h^2 + 4gamma - 17 on L >= h is trivial
# (Phi'(L) = 2(L-h) > 0), so Phi(L) <= Phi(V) < 0 for h <= L <= V.
# Degree rounding: sin(37.8 deg) >= h.  With x = 37.8*pi/180 and
# p(x) = x - x^3/6 + x^5/120 - x^7/5040 <= sin x for x >= 0 (alternating
# Taylor series with decreasing terms, truncated after a negative term), and p
# increasing on [0,1] (p'(x) = 1 - x^2/2 + x^4/24 - x^6/720 > 0 there), use
# pi >= 314159/100000.
pi_lo = F(314159, 100000)
x_lo = F(378, 10) * pi_lo / 180
check(x_lo <= 1 and 1 - x_lo**2 / 2 + x_lo**4 / 24 - x_lo**6 / 720 > 0, "p increasing on [0, x_lo]")
p_lo = x_lo - x_lo**3 / 6 + x_lo**5 / 120 - x_lo**7 / 5040
check(p_lo >= h, "sin(37.8 deg) >= p(x_lo) = %.6f >= h" % float(p_lo))

# ---------------- Part B ----------------
def clip(poly, a, b, c):
    """keep a*x + b*y <= c (exact)."""
    out = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        fp = a * p[0] + b * p[1] - c
        fq = a * q[0] + b * q[1] - c
        if fp <= 0:
            out.append(p)
        if (fp < 0 < fq) or (fq < 0 < fp):
            t = fp / (fp - fq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out

def area(poly):
    if len(poly) < 3:
        return F(0)
    s = F(0)
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2

def chord_y(poly, y0):
    xs = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        if (p[1] - y0) * (q[1] - y0) <= 0 and p[1] != q[1]:
            t = (y0 - p[1]) / (q[1] - p[1])
            xs.append(p[0] + t * (q[0] - p[0]))
    return (min(xs), max(xs)) if xs else None

def excess_poly(s, c, u, t):
    """corner excess for 'h' assignment at the bottom-left corner, square with
    edge directions (c,s), (-s,c); lowest vertex at height h-u, leftmost vertex
    at abscissa h-t.  Returns A - (h/2)(l_b + l_l) computed from polygons."""
    yB = h - u
    xL = h - t
    xB = xL + s                 # v_B = v_L + (s, -c)
    vB = (xB, yB)
    Q = [vB, (xB + c, yB + s), (xB + c - s, yB + s + c), (xB - s, yB + c)]
    A = area(clip(Q, 0, 1, h))                                 # S_b part
    A += area(clip(clip(Q, 1, 0, h), 0, -1, -h))               # R_l part
    cb = chord_y(Q, h)
    lb = cb[1] - cb[0] if cb else F(0)
    Qs = [(p[1], p[0]) for p in Q]
    cv = chord_y(Qs, h)
    ll = max(F(0), cv[1] - max(cv[0], h)) if cv else F(0)
    return A - h / 2 * (lb + ll)

def G_closed(s, c, u, t):
    t1 = (c - u) * s / c
    if t1 >= t:
        return None               # no straddle: Lemma 6 case (i)
    return ((u * u - h * u) / (2 * s * c) + t * t / (2 * s * c)
            - (c / s) * (t - t1) ** 2 / 2 - (h / 2) * (c - u + (s / c) * t))

pyth = [(F(3, 5), F(4, 5)), (F(20, 29), F(21, 29)), (F(12, 13), F(5, 13)),
        (F(8, 17), F(15, 17)), (F(119, 169), F(120, 169)),
        (F(696, 985), F(697, 985)), (F(65, 97), F(72, 97)),
        (F(48, 73), F(55, 73)), (F(88, 137), F(105, 137))]
nchk = nstr = 0
gamma_ok = True
for (a, b) in pyth:
    for (s, c) in ((a, b), (b, a)):
        if s < c or c < h:        # need theta in [45deg, 90deg - asin h]
            continue
        gA = G_closed(s, c, h, h)
        gA = gA if gA is not None else F(0)
        gamma_ok &= gA <= gamma_up
        N = 12
        for i in range(1, N + 1):
            for j in range(1, N + 1):
                u, t = h * i / N, h * j / N
                ep = excess_poly(s, c, u, t)
                gc = G_closed(s, c, u, t)
                nchk += 1
                if gc is None:
                    if ep > 0:
                        check(False, "no-straddle excess <= 0 at s=%s c=%s u=%s t=%s" % (s, c, u, t))
                else:
                    nstr += 1
                    if ep != gc:
                        check(False, "closed form mismatch at s=%s c=%s u=%s t=%s" % (s, c, u, t))
                    if ep > max(gA, F(0)):
                        check(False, "vertex maximum violated at s=%s c=%s" % (s, c))
check(True, "Part B: %d exact polygon evaluations (%d straddling) match closed form, <= G(h,h)" % (nchk, nstr))
check(gamma_ok, "Part B: G(h,h) <= gamma_up at all sampled Pythagorean angles")

# ---------------- Part C ----------------
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.abspath(os.path.join(here, "..", "..", "..", "..", ".."))
path = os.path.join(root, "archive", "legacy_workspace", "candidate_data.json")
d = json.load(open(path))
Lc = F(d["L"])
found = []
for q in d["squares"]:
    x, y = F(q["x"]), F(q["y"])
    cs, sn = abs(F(q["cos"])), abs(F(q["sin"]))
    half = (cs + sn) / 2                  # half axis projection (exact data)
    meets = (x - half < h) or (y - half < h) or (x + half > Lc - h) or (y + half > Lc - h)
    if meets and min(cs, sn) < h:
        found.append(q["i"])
check(len(found) > 0, "E1 control: squares meeting the frame with sin(tilt) < h: %s" % found)
print("ALL CHECKS PASS")
