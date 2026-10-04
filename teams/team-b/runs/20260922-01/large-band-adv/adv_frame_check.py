"""Independent adversarial checker for TEAM-B-R01-FRAME (worker large-band-adv).

Written from scratch; imports nothing from the producer's directory.
Python 3.12 standard library only.  Exact arithmetic: fractions.Fraction and an
exact quadratic field Q(sqrt2) (class R2) for the 45-degree cases.  Never run
with python -O (assertions are not used; failures call fail()).

Replay (from the repository root):
    python teams/team-b/runs/20260922-01/large-band-adv/adv_frame_check.py
Expected last line:  ADV VERDICT: PASS

Parts
  A  final inequality Phi(V) < 0 at h = 49/80 with isqrt enclosures of sqrt2,
     sqrt3999 (directions stated), side condition sqrt17 > 2h + sqrt2,
     sin(37.8 deg) >= 49/80 via a Machin lower bound for pi and the
     all-x>=0 Taylor lower bound T7(x) <= sin x.
  B  corner lemma: exact polygon clipping of the corner excess E over a grid of
     positions (u,t) in (0,h]^2 at many Pythagorean angles with
     cos phi in [h, 1/sqrt2], plus phi = 45 deg exactly in Q(sqrt2); checks
     E == closed form (cases i/ii), E <= G(A) = (c-h)/(2c) * D, G(A) <= gamma.
  C  randomized exact per-square stress test of the two per-square
     inequalities the theorem sums (strip ratio for squares containing no
     corner point in their interior; corner lemma with the orientation rule),
     at L = V, all 16 corner assignments, including degenerate placements
     (vertex / edge through a corner point, square touching two walls).
  D  negative controls: E1 (60-digit archive data), E1V
     (struct-extremal/e1v_certificate.json), E1-rational-at-V
     (lp-branch/e1_rational_at_V.json): each has a square meeting F_h with
     sin(fold tilt) < h, i.e. lies outside the excluded domain.
  E  consistency with HALFVOID: exact domain inclusion data and comparison of
     the two general bounds at L = V.
"""
from fractions import Fraction as Fr
from math import isqrt
import json, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
RUN = os.path.abspath(os.path.join(HERE, ".."))

h = Fr(49, 80)
V = Fr(11689, 2500)
NFAIL = 0


def fail(msg):
    global NFAIL
    NFAIL += 1
    print("FAIL:", msg)


def ok(cond, msg):
    if cond:
        print("ok   " + msg)
    else:
        fail(msg)


def sqrt_encl(n, digits=40):
    """Return (lo, hi) rationals with lo <= sqrt(n) <= hi.
    a = isqrt(n*D^2) satisfies a^2 <= n D^2 < (a+1)^2, hence a/D <= sqrt n < (a+1)/D."""
    D = 10 ** digits
    a = isqrt(n * D * D)
    assert a * a <= n * D * D < (a + 1) * (a + 1)
    return Fr(a, D), Fr(a + 1, D)


# ------------------------------------------------------------------ Part A
print("== Part A: final inequality, side conditions, degree rounding")
s2lo, s2hi = sqrt_encl(2)
q_lo, q_hi = sqrt_encl(3999)          # sqrt(1-h^2) = sqrt(3999)/80
ok(1 - h * h == Fr(3999, 6400), "1-h^2 = 3999/6400")
ok(2 * h * h <= 1, "h <= 1/sqrt2")
# gamma = (h/2) * X * Y, X = 1 - h sqrt2 (decreasing in sqrt2), Y = sqrt2 - sqrt3999/80
X_hi, X_lo = 1 - h * s2lo, 1 - h * s2hi
Y_hi, Y_lo = s2hi - q_lo / 80, s2lo - q_hi / 80
ok(X_lo > 0 and Y_lo > 0, "both factors of gamma certified positive")
g_hi = h / 2 * X_hi * Y_hi
g_lo = h / 2 * X_lo * Y_lo
print("     gamma(49/80) in [%.12f, %.12f]" % (float(g_lo), float(g_hi)))


def Phi(L, g):
    return L * L - 17 - 2 * h * (L - h) + 4 * g


phi_hi = Phi(V, g_hi)
phi_lo = Phi(V, g_lo)
print("     Phi(V) in [%.10f, %.10f]" % (float(phi_lo), float(phi_hi)))
ok(phi_hi < 0, "Phi(V) < 0 (upper enclosure)")
ok(Phi(V, g_hi) < Fr(-138, 10000), "margin: Phi(V) < -0.0138")
ok(Phi(V, g_lo) > Fr(-139, 10000), "margin: Phi(V) > -0.0139 (margin is 0.0138..)")
# Phi'(L) = 2(L-h) > 0 for L > h: Phi increasing, so Phi(L) <= Phi(V) < 0 on [h, V].
ok(17 > (2 * h + s2hi) ** 2, "sqrt17 > 2h + sqrt2 (so every packing with N=17 has L > 2h+sqrt2)")
ok(Fr(17) > h * h, "sqrt17 > h (monotonicity range)")

# pi lower bound by Machin: pi = 16 atan(1/5) - 4 atan(1/239).
# atan(x) = sum (-1)^k x^(2k+1)/(2k+1) with decreasing terms for 0<x<1:
# partial sums ending with a negative term are lower bounds, ending with a
# positive term upper bounds.


def atan_bounds(x, K=30):
    S = Fr(0)
    lo = hi = None
    for k in range(K):
        term = x ** (2 * k + 1) / (2 * k + 1)
        S = S + term if k % 2 == 0 else S - term
        if k % 2 == 0:
            hi = S
        else:
            lo = S
    return lo, hi


a5lo, a5hi = atan_bounds(Fr(1, 5))
a239lo, a239hi = atan_bounds(Fr(1, 239))
pi_lo = 16 * a5lo - 4 * a239hi
pi_hi = 16 * a5hi - 4 * a239lo
ok(pi_lo < pi_hi and pi_hi - pi_lo < Fr(1, 10 ** 30), "pi enclosure width < 1e-30")
x_lo = Fr(378, 10) * pi_lo / 180         # <= 37.8 deg in radians
ok(0 < x_lo < 1, "0 < x_lo < 1")
# For all x >= 0: sin x >= x - x^3/6 + x^5/120 - x^7/5040 (integrate cos x <= 1
# seven times, alternating); sin increasing on [0, pi/2] and x_lo <= x <= pi/2.
T7 = x_lo - x_lo ** 3 / 6 + x_lo ** 5 / 120 - x_lo ** 7 / 5040
print("     sin(37.8 deg) >= %.9f ; h = %.9f" % (float(T7), float(h)))
ok(T7 > h, "sin(37.8 deg) > 49/80, so sin a < 49/80 implies a < 37.8 deg")
# explicit threshold: L* = h + sqrt(17 - h^2 - 4 gamma) > V  <=>  (V-h)^2 < 17-h^2-4gamma
ok((V - h) ** 2 < 17 - h * h - 4 * g_hi, "explicit form: h + sqrt(17-h^2-4gamma) > V")


# ------------------------------------------------------------------ exact Q(sqrt2)
class R2:
    """a + b*sqrt2 with Fraction a, b (exact)."""
    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a = Fr(a)
        self.b = Fr(b)

    @staticmethod
    def c(x):
        return x if isinstance(x, R2) else R2(x)

    def __add__(s, o):
        o = R2.c(o); return R2(s.a + o.a, s.b + o.b)
    __radd__ = __add__

    def __sub__(s, o):
        o = R2.c(o); return R2(s.a - o.a, s.b - o.b)

    def __rsub__(s, o):
        return R2.c(o) - s

    def __neg__(s):
        return R2(-s.a, -s.b)

    def __mul__(s, o):
        o = R2.c(o); return R2(s.a * o.a + 2 * s.b * o.b, s.a * o.b + s.b * o.a)
    __rmul__ = __mul__

    def __truediv__(s, o):
        o = R2.c(o)
        n = o.a * o.a - 2 * o.b * o.b
        if n == 0:
            raise ZeroDivisionError
        return s * R2(o.a / n, -o.b / n)

    def __rtruediv__(s, o):
        return R2.c(o) / s

    def sign(s):
        a, b = s.a, s.b
        if a >= 0 and b >= 0:
            return 0 if (a == 0 and b == 0) else 1
        if a <= 0 and b <= 0:
            return -1
        d = a * a - 2 * b * b
        if a > 0:          # b < 0
            return (d > 0) - (d < 0)
        return (d < 0) - (d > 0)   # a < 0 < b

    def _cmp(s, o):
        return (s - R2.c(o)).sign()

    def __lt__(s, o): return s._cmp(o) < 0
    def __le__(s, o): return s._cmp(o) <= 0
    def __gt__(s, o): return s._cmp(o) > 0
    def __ge__(s, o): return s._cmp(o) >= 0
    def __eq__(s, o): return s._cmp(o) == 0
    def __hash__(s): return hash((s.a, s.b))

    def __float__(s):
        return float(s.a) + float(s.b) * 2 ** 0.5


# ------------------------------------------------------------------ geometry (generic exact field)
def clip(poly, a, b, cc):
    """Sutherland-Hodgman: keep a*x + b*y <= cc."""
    out = []
    n = len(poly)
    for i in range(n):
        P, Qp = poly[i], poly[(i + 1) % n]
        fp = a * P[0] + b * P[1] - cc
        fq = a * Qp[0] + b * Qp[1] - cc
        if fp <= 0:
            out.append(P)
        if (fp < 0 and fq > 0) or (fp > 0 and fq < 0):
            lam = fp / (fp - fq)
            out.append((P[0] + lam * (Qp[0] - P[0]), P[1] + lam * (Qp[1] - P[1])))
    return out


def area(poly):
    if len(poly) < 3:
        return 0
    s = 0
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        s = s + (x1 * y2 - x2 * y1)
    return s / 2 if s >= 0 else -s / 2


def rect_clip(poly, x0, x1, y0, y1):
    p = clip(poly, -1, 0, -x0)
    p = clip(p, 1, 0, x1)
    p = clip(p, 0, -1, -y0)
    p = clip(p, 0, 1, y1)
    return p


def chord(poly, axis, val, lo, hi):
    """length of (closed convex polygon) cap line {coord_axis = val} within
    the other coordinate range [lo, hi]."""
    other = 1 - axis
    pts = []
    n = len(poly)
    for i in range(n):
        P, Qp = poly[i], poly[(i + 1) % n]
        dp, dq = P[axis] - val, Qp[axis] - val
        if dp == 0:
            pts.append(P[other])
        if (dp < 0 and dq > 0) or (dp > 0 and dq < 0):
            lam = dp / (dp - dq)
            pts.append(P[other] + lam * (Qp[other] - P[other]))
    if not pts:
        return 0
    a, b = min(pts), max(pts)
    a = a if a > lo else lo
    b = b if b < hi else hi
    return b - a if b > a else 0


def square_from_lowest(xB, yB, c, s):
    """vertices v, v+e, v+e+f, v+f with e=(c,s), f=(-s,c) (counter-clockwise)."""
    return [(xB, yB), (xB + c, yB + s), (xB + c - s, yB + s + c), (xB - s, yB + c)]


def strictly_inside(poly, P):
    n = len(poly)
    for i in range(n):
        A, B = poly[i], poly[(i + 1) % n]
        cr = (B[0] - A[0]) * (P[1] - A[1]) - (B[1] - A[1]) * (P[0] - A[0])
        if not cr > 0:            # CCW polygon: interior is to the left
            return False
    return True


# ------------------------------------------------------------------ Part B
print("== Part B: corner lemma by exact clipping")
BIG = Fr(4)   # far ends of S_b and R_l (> h + sqrt2); the corner square cannot reach them


def corner_excess(c, s, u, t):
    """H assignment at BL: S_b = [0,BIG]x[0,h], R_l = [0,h]x[h,BIG]."""
    yB = h - u
    xL = h - t
    xB = xL + s
    Q = square_from_lowest(xB, yB, c, s)
    Ab = area(rect_clip(Q, 0, BIG, 0, h))
    Al = area(rect_clip(Q, 0, h, h, BIG))
    lb = chord(Q, 1, h, 0, BIG)
    ll = chord(Q, 0, h, h, BIG)
    return Ab + Al - h / 2 * (lb + ll), Q


def closed_form(c, s, u, t):
    r = c - u
    t1 = r * s / c
    if t1 >= t:
        return ((u - h) * u + (t - h) * t) / (2 * s * c)
    return (((c - r) ** 2 - h * (c - r)) / (2 * s * c) + s / (2 * c) * t * t + t * r
            - s / (2 * c) * r * r - h / 2 * (r + s / c * t))


def GA(c, s):
    return (c - h) / (2 * c) * (h * (c + s) - s * c)


# Pythagorean angles with h <= c <= s  (phi in [45 deg, 90 deg - arcsin h])
angles = []
for m in range(2, 80):
    for n in range(1, m):
        a_, b_ = m * m - n * n, 2 * m * n
        d = m * m + n * n
        c_, s_ = Fr(min(a_, b_), d), Fr(max(a_, b_), d)
        if c_ >= h and (c_, s_) not in angles:
            angles.append((c_, s_))
angles.sort()
print("     %d Pythagorean angles with h <= cos(phi) <= sin(phi), c in [%.5f, %.5f]"
      % (len(angles), float(angles[0][0]), float(angles[-1][0])))
grid = [h * Fr(k, 12) for k in range(1, 13)] + [h * Fr(1, 97), h * Fr(96, 97)]
maxE = None
maxinfo = None
nint = 0
nclosed_bad = 0
nGA_bad = 0
for (c_, s_) in angles:
    gA = GA(c_, s_)
    if gA > g_hi:
        fail("G(A) > gamma at c=%s" % c_)
    for u in grid:
        for t in grid:
            E, Q = corner_excess(c_, s_, u, t)
            if not strictly_inside(Q, (h, h)):
                continue
            if any(p[0] < 0 or p[1] < 0 for p in Q):
                continue
            nint += 1
            if E != closed_form(c_, s_, u, t):
                nclosed_bad += 1
            if E > max(gA, 0):
                nGA_bad += 1
            if maxE is None or E > maxE:
                maxE, maxinfo = E, (c_, u, t)
ok(nclosed_bad == 0, "clipping == closed form (i)/(ii) on %d admissible corner placements" % nint)
ok(nGA_bad == 0, "E <= max(0, G(A)) on all of them")
print("     max E over rational grid = %.8f at c=%.5f u/h=%.3f t/h=%.3f (gamma <= %.8f)"
      % (float(maxE), float(maxinfo[0]), float(maxinfo[1] / h), float(maxinfo[2] / h), float(g_hi)))
ok(maxE <= g_lo, "max E <= gamma (rational grid)")

# exactly 45 degrees in Q(sqrt2)
r2 = R2(0, Fr(1, 2))        # 1/sqrt2
hh = R2(h)
cnt45 = 0
bad45 = 0
max45 = None
for u in grid:
    for t in grid:
        uu, tt = R2(u), R2(t)
        yB = hh - uu
        xL = hh - tt
        xB = xL + r2
        Q = square_from_lowest(xB, yB, r2, r2)
        if not strictly_inside(Q, (hh, hh)):
            continue
        if any(p[0] < 0 or p[1] < 0 for p in Q):
            continue
        cnt45 += 1
        Ab = area(rect_clip(Q, R2(0), R2(BIG), R2(0), hh))
        Al = area(rect_clip(Q, R2(0), hh, hh, R2(BIG)))
        lb = chord(Q, 1, hh, R2(0), R2(BIG))
        ll = chord(Q, 0, hh, hh, R2(BIG))
        E = Ab + Al - hh / 2 * (lb + ll)
        # closed form in Q(sqrt2)
        c_, s_ = r2, r2
        r = c_ - uu
        t1 = r * s_ / c_
        if t1 >= tt:
            G = ((uu - hh) * uu + (tt - hh) * tt) / (2 * s_ * c_)
        else:
            G = (((c_ - r) * (c_ - r) - hh * (c_ - r)) / (2 * s_ * c_) + s_ / (2 * c_) * tt * tt + tt * r
                 - s_ / (2 * c_) * r * r - hh / 2 * (r + s_ / c_ * tt))
        if not (E == G):
            bad45 += 1
        if max45 is None or E > max45:
            max45 = E
gA45 = (r2 - hh) / (2 * r2) * (hh * (r2 + r2) - r2 * r2)
ok(bad45 == 0, "45 deg exact (Q(sqrt2)): clipping == closed form on %d placements" % cnt45)
ok(max45 == gA45, "45 deg: max over grid attained at u=t=h and equals G(A) = %.8f" % float(gA45))
ok(gA45 <= R2(g_lo), "45 deg: G(A) <= gamma(h)")

# ------------------------------------------------------------------ Part C
print("== Part C: randomized exact per-square stress test at L = V")
L = V
Pts = {"BL": (h, h), "BR": (L - h, h), "TL": (h, L - h), "TR": (L - h, L - h)}


def regions(assign):
    """assign: dict corner -> 'H' or 'V'. Returns list of (name, rect, axis, val, lo, hi)
    where rect = (x0,x1,y0,y1) and the inner side is {coord_axis = val} x [lo,hi]."""
    xb0 = 0 if assign["BL"] == "H" else h
    xb1 = L if assign["BR"] == "H" else L - h
    xt0 = 0 if assign["TL"] == "H" else h
    xt1 = L if assign["TR"] == "H" else L - h
    yl0 = h if assign["BL"] == "H" else 0
    yl1 = L - h if assign["TL"] == "H" else L
    yr0 = h if assign["BR"] == "H" else 0
    yr1 = L - h if assign["TR"] == "H" else L
    return [
        ("b", (xb0, xb1, 0, h), 1, h, xb0, xb1),
        ("t", (xt0, xt1, L - h, L), 1, L - h, xt0, xt1),
        ("l", (0, h, yl0, yl1), 0, h, yl0, yl1),
        ("r", (L - h, L, yr0, yr1), 0, L - h, yr0, yr1),
    ]


def total_area_check(assign):
    tot = sum((R[1] - R[0]) * (R[3] - R[2]) for _, R, *_ in regions(assign))
    lam = sum(hi - lo for *_, lo, hi in regions(assign))
    return tot == 4 * h * (L - h) and lam == 4 * L - 4 * h


allassign = []
for k in range(16):
    allassign.append({cn: ("H" if (k >> i) & 1 else "V") for i, cn in enumerate(["BL", "BR", "TL", "TR"])})
ok(all(total_area_check(a) for a in allassign), "all 16 assignments: regions tile F_h (area 4h(L-h)), inner sides total 4L-4h")


def square_center(cx, cy, c, s):
    e = (c / 2, s / 2)
    f = (-s / 2, c / 2)
    return [(cx - e[0] - f[0], cy - e[1] - f[1]), (cx + e[0] - f[0], cy + e[1] - f[1]),
            (cx + e[0] + f[0], cy + e[1] + f[1]), (cx - e[0] + f[0], cy - e[1] + f[1])]


def rule_assign(corner, c, s):
    """orientation rule: phi >= pi/4 (s >= c) -> the corner square goes to the strip whose image
    under the rotation sigma_k taking corner k to BL is the bottom strip. sigma_k: BL: id; BR: rotation by
    +pi/2 takes BR to BL? We encode directly: under sigma_k, 'H' at BL corresponds to:
      BL: bottom strip (H);  BR: right strip (V);  TR: top strip (H);  TL: left strip (V)
    (rotations by -pi/2 about the centre map BR->BL with right->bottom, etc.).  phi is preserved by
    these rotations.  If phi < pi/4 the other strip is chosen."""
    base = {"BL": "H", "BR": "V", "TR": "H", "TL": "V"}[corner]
    if s >= c:
        return base
    return "V" if base == "H" else "H"


rng = random.Random(20260922)
pyth = []
for m in range(2, 60):
    for n in range(1, m):
        d = m * m + n * n
        a_, b_ = Fr(m * m - n * n, d), Fr(2 * m * n, d)
        if min(a_, b_) >= h:
            pyth.append((a_, b_))
            pyth.append((b_, a_))
print("     %d Pythagorean orientations with sin(fold tilt) >= h" % len(pyth))


def excesses(Q, assign):
    out = {}
    for name, (x0, x1, y0, y1), axis, val, lo, hi in regions(assign):
        A = area(rect_clip(Q, x0, x1, y0, y1))
        l = chord(Q, axis, val, lo, hi)
        out[name] = A - h / 2 * l
    return out


corner_regions = {"BL": ("b", "l"), "BR": ("b", "r"), "TL": ("t", "l"), "TR": ("t", "r")}
n_non = n_cor = 0
bad_non = bad_cor = 0
n_degen = 0
max_cor = Fr(-10)
max_wrong = Fr(-10)
samples = []
DEN = 4000
R45 = R2(0, Fr(1, 2))


def run_trial(trial, c, s, exact45=False):
    global n_non, n_cor, bad_non, bad_cor, n_degen, max_cor, max_wrong
    mode = trial % 4
    if mode == 0:        # anywhere
        cx = Fr(rng.randint(0, int(L * DEN)), DEN)
        cy = Fr(rng.randint(0, int(L * DEN)), DEN)
    else:                # near a random corner point of the frame
        cn = rng.choice(list(Pts))
        px, py = Pts[cn]
        cx = px + Fr(rng.randint(-DEN, DEN), DEN)
        cy = py + Fr(rng.randint(-DEN, DEN), DEN)
    Q = square_center(cx, cy, c, s)
    degen = False
    if mode == 3:        # degenerate placement: a vertex or an edge point exactly on a corner point
        degen = True
        cn = rng.choice(list(Pts))
        px, py = Pts[cn]
        k = rng.randint(0, 3)
        if rng.random() < 0.5:
            dx, dy = px - Q[k][0], py - Q[k][1]
        else:
            A, B = Q[k], Q[(k + 1) % 4]
            lam = Fr(rng.randint(1, 9), 10)
            dx, dy = px - (A[0] + lam * (B[0] - A[0])), py - (A[1] + lam * (B[1] - A[1]))
        Q = [(p[0] + dx, p[1] + dy) for p in Q]
    if trial % 5 == 1:   # push against the nearest two walls (touching both)
        mnx = min(p[0] for p in Q); mny = min(p[1] for p in Q)
        mxx = max(p[0] for p in Q); mxy = max(p[1] for p in Q)
        dx = -mnx if mnx < L - mxx else L - mxx
        dy = -mny if mny < L - mxy else L - mxy
        Q = [(p[0] + dx, p[1] + dy) for p in Q]
    if any(p[0] < 0 or p[1] < 0 or p[0] > L or p[1] > L for p in Q):
        return
    if degen:
        n_degen += 1
    inside = [cn for cn, P in Pts.items() if strictly_inside(Q, P)]
    if len(inside) > 1:
        fail("square contains two corner points")
        return
    if not inside:
        n_non += 1
        for a in (allassign[rng.randrange(16)], allassign[rng.randrange(16)]):
            ex = excesses(Q, a)
            if any(v > 0 for v in ex.values()):
                bad_non += 1
                samples.append(("non", Q, a, ex))
    else:
        cn = inside[0]
        n_cor += 1
        for a in allassign:
            ex = excesses(Q, a)
            rb = corner_regions[cn]
            others = [k for k in ex if k not in rb]
            if any(ex[k] != 0 for k in others):
                bad_cor += 1
            tot = ex[rb[0]] + ex[rb[1]]
            if a[cn] == rule_assign(cn, c, s) or exact45:
                if tot > g_lo:
                    bad_cor += 1
                    samples.append(("cor", Q, a, ex))
                if tot > max_cor:
                    max_cor = tot
            else:
                if tot > max_wrong:
                    max_wrong = tot


for trial in range(6000):
    c, s = rng.choice(pyth)
    run_trial(trial, c, s)
print("     rational angles: %d non-corner, %d corner squares, %d degenerate placements"
      % (n_non, n_cor, n_degen))
for trial in range(600):
    run_trial(trial, R45, R45, exact45=True)
print("     + exactly 45 deg (Q(sqrt2)), both assignments checked for corner squares")
ok(bad_non == 0, "strip ratio: %d squares with no corner point inside, all regions excess <= 0" % n_non)
ok(bad_cor == 0, "corner rule: %d corner squares, excess <= gamma, other regions exactly 0" % n_cor)
print("     max corner excess (rule assignment) = %.6f ; max with the wrong assignment = %.6f"
      % (float(max_cor), float(max_wrong)))
ok(max_wrong > g_hi, "the orientation rule is necessary: wrong assignment exceeds gamma")
for smp in samples[:3]:
    print("     sample:", smp[0], [(float(p[0]), float(p[1])) for p in smp[1]], smp[2], {k: float(v) for k, v in smp[3].items()})

# ------------------------------------------------------------------ Part D
print("== Part D: negative controls (outside the excluded domain)")


def sin_fold(c, s):
    c, s = abs(c), abs(s)
    return c if c < s else s


def analyse(tag, L_, sq):
    """sq: list of (cx, cy, c, s) with c^2+s^2 = 1 (exact) or decimal-derived."""
    meet = []
    small = []
    for i, (cx, cy, c, s) in enumerate(sq):
        Q = square_center(cx, cy, c, s)
        outside = any(p[0] < h or p[0] > L_ - h or p[1] < h or p[1] > L_ - h for p in Q)
        if outside:
            meet.append(i)
            if sin_fold(c, s) < h:
                small.append(i)
    lhs = L_ * L_ - 17
    print("     %s: L=%.10f ; squares meeting F_h: %s ; of these sin(fold tilt) < h: %s"
          % (tag, float(L_), meet, small))
    ok(len(small) > 0, "%s lies outside the excluded domain" % tag)
    bnd = 2 * h * (L_ - h) - 4 * g_hi
    print("     %s: L^2-17 = %.6f vs 2h(L-h)-4gamma >= %.6f (inequality %s; allowed since outside domain)"
          % (tag, float(lhs), float(bnd), "holds" if lhs >= bnd else "FAILS"))


e1 = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
analyse("E1 (60-digit)", Fr(e1["L"]),
        [(Fr(q["x"]), Fr(q["y"]), Fr(q["cos"]), Fr(q["sin"])) for q in e1["squares"]])
ev = json.load(open(os.path.join(RUN, "struct-extremal", "e1v_certificate.json")))
sq = []
for q in ev["squares_E1V"]:
    r = Fr(q["half_angle_tangent"])
    c, s = (1 - r * r) / (1 + r * r), 2 * r / (1 + r * r)
    sq.append((Fr(q["cx"]), Fr(q["cy"]), c, s))
ok(all(c * c + s * s == 1 for _, _, c, s in sq), "E1V rotations exactly orthogonal")
analyse("E1V", Fr(ev["V"]), sq)
er = json.load(open(os.path.join(RUN, "lp-branch", "e1_rational_at_V.json")))
sq = [(Fr(q["x"]), Fr(q["y"]), Fr(q["cos"]), Fr(q["sin"])) for q in er["squares"]]
ok(all(c * c + s * s == 1 for _, _, c, s in sq), "E1-rational-at-V rotations exactly orthogonal")
analyse("E1-rational-at-V", Fr(er["L"]), sq)

# ------------------------------------------------------------------ Part E
print("== Part E: consistency with HALFVOID (struct-extremal)")
h0 = V * (V * V - 17) / 34
ok(h0 == Fr(355143625769, 531250000000), "HALFVOID h0 = V(V^2-17)/34 as stated")
ok(h0 > h, "h0 > 49/80, so for every h1 in (h0, 1/sqrt2]: HALFVOID domain(h1) is contained in FRAME domain(49/80)")
# FRAME bound vs HALFVOID bound at L = V, h = 49/80 (both are lower bounds on L^2 - N)
frame_b = 2 * h * (V - h) - 4 * g_hi
hv_b = 2 * V * V * h / (V + 2 * h)
print("     at L=V, h=49/80: FRAME bound >= %.6f, HALFVOID bound = %.6f, V^2-17 = %.6f"
      % (float(frame_b), float(hv_b), float(V * V - 17)))
ok(frame_b > hv_b, "FRAME's bound is the stronger one at h=49/80, L=V (no inconsistency: both are lower bounds)")

# ------------------------------------------------------------------ Part F
print("== Part F: attempted tight admissible configurations (exact); frame void vs bound")


def sat_disjoint(P1, P2):
    """closed convex polygons have disjoint interiors iff some edge normal separates them weakly."""
    for poly in (P1, P2):
        n = len(poly)
        for i in range(n):
            A, B = poly[i], poly[(i + 1) % n]
            nx, ny = B[1] - A[1], A[0] - B[0]
            p1 = [nx * p[0] + ny * p[1] for p in P1]
            p2 = [nx * p[0] + ny * p[1] for p in P2]
            if max(p1) <= min(p2) or max(p2) <= min(p1):
                return True
    return False


def admissible(sqs, L_):
    for Q in sqs:
        if any(p[0] < 0 or p[1] < 0 or p[0] > L_ or p[1] > L_ for p in Q):
            return False
    for i in range(len(sqs)):
        for j in range(i + 1, len(sqs)):
            if not sat_disjoint(sqs[i], sqs[j]):
                return False
    return True


def frame_void(sqs, L_, hh_):
    cov = 0
    for Q in sqs:
        cov = cov + (area(Q) - area(rect_clip(Q, hh_, L_ - hh_, hh_, L_ - hh_)))
    return 4 * hh_ * (L_ - hh_) - cov


# F1: h = 3/5, all frame squares of fold tilt arcsin(3/5) (3-4-5 rotation), staircase rows with
#     per-wall equality in Lemma 5 and corner squares pushed into the corners (C4 symmetric), L = 39/10.
h3 = Fr(3, 5)
L3 = Fr(39, 10)
c3, s3 = Fr(3, 5), Fr(4, 5)
row = [square_from_lowest(Fr(4, 5) + Fr(5, 4) * k, Fr(0), c3, s3) for k in range(2)]


def rot(Q, L_):
    return [(L_ - p[1], p[0]) for p in Q]


sqs = []
for Q in row:
    R_ = Q
    for j in range(4):
        sqs.append(R_)
        R_ = rot(R_, L3)
ok(admissible(sqs, L3), "F1: 8 squares (fold tilt arcsin 3/5) admissible in [0,39/10]^2")
s2l, s2h = sqrt_encl(2)
g3_hi = h3 / 2 * (1 - h3 * s2l) * (s2h - Fr(4, 5))
fv = frame_void(sqs, L3, h3)
bnd3 = 2 * h3 * (L3 - h3) - 4 * g3_hi
print("     F1: frame void = %s = %.6f ; bound 2h(L-h)-4gamma <= %.6f ; 2h(L-h) = %.6f"
      % (fv, float(fv), float(bnd3), float(2 * h3 * (L3 - h3))))
ok(fv >= bnd3, "F1: frame void >= bound (as the proof predicts)")

# F2: all squares at exactly 45 deg: 18 diamonds edge-to-edge in [0, 7/sqrt2]^2 (Q(sqrt2)); h = 1/sqrt2, gamma = 0.
rt = R2(0, Fr(1, 2))                      # 1/sqrt2
L45 = R2(0, Fr(7, 2))                     # 7/sqrt2
diam = []
for m in range(1, 7):
    for n in range(1, 7):
        if (m - n) % 2 == 0:
            cx, cy = rt * m, rt * n
            diam.append([(cx, cy - rt), (cx + rt, cy), (cx, cy + rt), (cx - rt, cy)])
ok(len(diam) == 18 and admissible(diam, L45), "F2: 18 unit squares at 45 deg admissible in [0,7/sqrt2]^2")
lhs45 = L45 * L45 - 18
bnd45 = 2 * rt * (L45 - rt)
print("     F2: L^2 - N = %.6f ; bound 2h(L-h) at h=1/sqrt2 = %.6f ; frame void = %.6f"
      % (float(lhs45), float(bnd45), float(frame_void(diam, L45, rt))))
ok(lhs45 >= bnd45 and frame_void(diam, L45, rt) >= bnd45, "F2: L^2-N >= frame void >= 2h(L-h) (theorem respected)")
# the same packing at h = 49/80 (all squares have sin a = 1/sqrt2 >= 49/80)
bndF2 = 2 * h * (L45 - h) - 4 * R2(g_hi)
ok(frame_void(diam, L45, R2(h)) >= bndF2, "F2 at h=49/80: frame void >= 2h(L-h)-4gamma")

print()
print("ADV VERDICT: " + ("PASS" if NFAIL == 0 else "FAIL (%d)" % NFAIL))
