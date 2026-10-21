"""Team A xaudit-b-struct: own exact kernel (Fraction only, stdlib only).

No Team B code is imported. Team B *data* (exact rational packings at L = V)
is read with `git show` from the immutable commit 49d4f23 as a negative control,
as the worker rules require.
"""
from fractions import Fraction as Fr
from math import isqrt
import json
import os
import subprocess

GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", ".."))
V = Fr(11689, 2500)


# ---------------------------------------------------------------- enclosures
def sqrt_encl(q, digits=40):
    """Rational lo <= sqrt(q) <= hi, width 10^-digits."""
    q = Fr(q)
    D = 10 ** digits
    a = isqrt(q.numerator * D * D // q.denominator)
    lo = Fr(a, D)
    hi = Fr(a + 1, D)
    assert lo * lo <= q <= hi * hi
    return lo, hi


def atan_bounds(x, n):
    """Alternating series for atan(x), 0<x<1: returns (lo, hi)."""
    x = Fr(x)
    s = Fr(0)
    partial = []
    for k in range(n):
        s += (-1) ** k * x ** (2 * k + 1) / (2 * k + 1)
        partial.append(s)
    # partial sums alternate around the limit (terms decreasing)
    last, prev = partial[-1], partial[-2]
    return min(last, prev), max(last, prev)


def pi_bounds():
    a_lo, a_hi = atan_bounds(Fr(1, 5), 30)
    b_lo, b_hi = atan_bounds(Fr(1, 239), 12)
    lo = 16 * a_lo - 4 * b_hi
    hi = 16 * a_hi - 4 * b_lo
    assert lo < hi and hi - lo < Fr(1, 10 ** 30)
    return lo, hi


def sin_lower(x):
    """Lower bound of sin(x) for 0 < x < 1: Taylor truncated after a negative term."""
    x = Fr(x)
    assert 0 < x < 1
    return x - x ** 3 / 6 + x ** 5 / 120 - x ** 7 / 5040


def sin_deg_lower(deg):
    pi_lo, _ = pi_bounds()
    return sin_lower(Fr(deg) * pi_lo / 180)  # sin increasing on [0, pi/2]


# ---------------------------------------------------------------- polygons
def area(P):
    s = Fr(0)
    n = len(P)
    for i in range(n):
        x1, y1 = P[i]
        x2, y2 = P[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2


def clip(P, a, b, c):
    """Keep the part of convex polygon P with a*x + b*y <= c (exact)."""
    out = []
    n = len(P)
    for i in range(n):
        p = P[i]
        q = P[(i + 1) % n]
        fp = a * p[0] + b * p[1] - c
        fq = a * q[0] + b * q[1] - c
        if fp <= 0:
            out.append(p)
        if (fp < 0 < fq) or (fq < 0 < fp):
            t = fp / (fp - fq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def clip_box(P, x0, x1, y0, y1):
    P = clip(P, 1, 0, x1)
    if P:
        P = clip(P, -1, 0, -x0)
    if P:
        P = clip(P, 0, 1, y1)
    if P:
        P = clip(P, 0, -1, -y0)
    return P


def clip_convex(P, Q):
    """P intersect Q for convex polygons, Q counterclockwise."""
    R = P
    n = len(Q)
    for i in range(n):
        if not R:
            return []
        (x1, y1), (x2, y2) = Q[i], Q[(i + 1) % n]
        # inside of CCW edge: cross((x2-x1,y2-y1),(x-x1,y-y1)) >= 0
        a = (y2 - y1)
        b = -(x2 - x1)
        c = a * x1 + b * y1
        R = clip(R, a, b, c)
    return R


def ccw(P):
    s = Fr(0)
    for i in range(len(P)):
        x1, y1 = P[i]
        x2, y2 = P[(i + 1) % len(P)]
        s += x1 * y2 - x2 * y1
    return P if s > 0 else list(reversed(P))


def interiors_meet(P, Q):
    """Exact SAT: interiors of convex polygons P, Q intersect (positive-area overlap)."""
    for poly in (P, Q):
        n = len(poly)
        for i in range(n):
            (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
            nx, ny = (y2 - y1), -(x2 - x1)
            pp = [nx * x + ny * y for x, y in P]
            qq = [nx * x + ny * y for x, y in Q]
            if max(pp) <= min(qq) or max(qq) <= min(pp):
                return False
    return True


def chord_len_h(P, y):
    """Length of the section of convex polygon P with the horizontal line at height y."""
    xs = []
    n = len(P)
    for i in range(n):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % n]
        if y1 == y2:
            if y1 == y:
                xs += [x1, x2]
            continue
        if min(y1, y2) <= y <= max(y1, y2):
            t = (y - y1) / (y2 - y1)
            xs.append(x1 + t * (x2 - x1))
    return (max(xs) - min(xs)) if xs else Fr(0)


def chord_len_v(P, x):
    return chord_len_h([(y, xx) for xx, y in P], x)


# ---------------------------------------------------------------- squares
def square(cx, cy, c, s):
    """Unit square centred at (cx,cy) with exact rotation (c,s), c^2+s^2=1. CCW."""
    assert c * c + s * s == 1
    h = Fr(1, 2)
    pts = []
    for (px, py) in ((-h, -h), (h, -h), (h, h), (-h, h)):
        pts.append((cx + c * px - s * py, cy + s * px + c * py))
    return pts


def sin_fold(c, s):
    """sin of the folded tilt a = dist(theta, (pi/2)Z)."""
    return min(abs(c), abs(s))


def pyth(r):
    r = Fr(r)
    return (1 - r * r) / (1 + r * r), 2 * r / (1 + r * r)


# ---------------------------------------------------------------- data
def git_show_json(spec):
    out = subprocess.run([GIT, "-C", ROOT, "show", spec], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def load_E1R():
    d = git_show_json("49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json")
    L = Fr(d["L"])
    sq = []
    for q in d["squares"]:
        c, s = Fr(q["cos"]), Fr(q["sin"])
        sq.append((Fr(q["x"]), Fr(q["y"]), c, s))
    return L, sq


def load_E1V():
    d = git_show_json("49d4f23:teams/team-b/runs/20260922-01/struct-extremal/e1v_certificate.json")
    L = Fr(d["V"])
    sq = []
    for q in d["squares_E1V"]:
        c, s = pyth(Fr(q["half_angle_tangent"]))
        sq.append((Fr(q["cx"]), Fr(q["cy"]), c, s))
    return L, sq


def load_E1_archive():
    """E1 at U: 60-digit decimals read as exact rationals. The (cos, sin) pairs are
    not exactly on the unit circle, so this object is only used for statements that
    do not depend on exact unit side length (which squares are near-axis and touch
    or approach which walls)."""
    with open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")) as f:
        d = json.load(f)
    L = Fr(d["L"])
    sq = [(Fr(q["x"]), Fr(q["y"]), Fr(q["cos"]), Fr(q["sin"])) for q in d["squares"]]
    return L, sq


def check_admissible(L, sq):
    polys = [square(*q) for q in sq]
    for P in polys:
        for x, y in P:
            if not (0 <= x <= L and 0 <= y <= L):
                return False, "containment"
    for i in range(len(polys)):
        for j in range(i + 1, len(polys)):
            if interiors_meet(polys[i], polys[j]):
                return False, "overlap %d %d" % (i, j)
    return True, "ok"
