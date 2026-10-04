"""cons-sym geometry utilities (Python 3.12 stdlib only).

Float functions are DISCOVERY/VALIDATION aids only. The exact functions use
fractions.Fraction and mirror the master verifier's vertex/projection test.
Configurations: dict {"L": str, "squares": [{"x","y","theta"}...]} in container
coordinates [0,L]^2 (x,y = centre, theta = signed orientation in radians).
Residual convention: wall residual = min over 68 vertices of (x, y, L-x, L-y);
pair residual = max over the 4 edge normals of the pair of the separation gap
max(min(B)-max(A), min(A)-max(B)); nonnegative = feasible.
"""
from fractions import Fraction as F
import math

N = 17
SIGNS = ((-1, -1), (1, -1), (1, 1), (-1, 1))


def load(cfg):
    L = float(cfg['L'])
    sq = [(float(q['x']), float(q['y']), float(q['theta'])) for q in cfg['squares']]
    assert len(sq) == N
    return L, sq


def fvertices(x, y, t):
    c, s = math.cos(t), math.sin(t)
    return [(x + (a * c - b * s) / 2, y + (a * s + b * c) / 2) for a, b in SIGNS]


def float_residuals(L, sq):
    P = [fvertices(*q) for q in sq]
    wall = min(min(x, y, L - x, L - y) for poly in P for x, y in poly)
    pair, arg = math.inf, None
    for i in range(N):
        for j in range(i + 1, N):
            best = -math.inf
            for k in (i, j):
                c, s = math.cos(sq[k][2]), math.sin(sq[k][2])
                for nx, ny in ((c, s), (-s, c)):
                    a = [nx * x + ny * y for x, y in P[i]]
                    b = [nx * x + ny * y for x, y in P[j]]
                    best = max(best, min(b) - max(a), min(a) - max(b))
            if best < pair:
                pair, arg = best, (i, j)
    return wall, pair, arg


def fold(t):
    """Orientation modulo pi/2, folded into [-pi/4, pi/4)."""
    u = math.fmod(t, math.pi / 2)
    if u < -math.pi / 4:
        u += math.pi / 2
    if u >= math.pi / 4:
        u -= math.pi / 2
    return u


# the 8 container symmetries acting on centred coordinates; theta -> eps*theta (mod pi/2)
SYMS = [((1, 0, 0, 1), 1), ((0, -1, 1, 0), 1), ((-1, 0, 0, -1), 1), ((0, 1, -1, 0), 1),
        ((-1, 0, 0, 1), -1), ((1, 0, 0, -1), -1), ((0, 1, 1, 0), -1), ((0, -1, -1, 0), -1)]


def centred(L, sq):
    return [(x - L / 2, y - L / 2, fold(t)) for x, y, t in sq]


def _bottleneck(cost):
    """min over permutations of max cost[i][p(i)] (binary search + augmenting paths)."""
    vals = sorted({v for row in cost for v in row})
    n = len(cost)

    def feasible(th):
        match = [-1] * n

        def aug(i, seen):
            for j in range(n):
                if cost[i][j] <= th and not seen[j]:
                    seen[j] = True
                    if match[j] < 0 or aug(match[j], seen):
                        match[j] = i
                        return True
            return False
        return all(aug(i, [False] * n) for i in range(n))
    lo, hi = 0, len(vals) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if feasible(vals[mid]):
            hi = mid
        else:
            lo = mid + 1
    return vals[lo]


def distance(A, B):
    """Explicit metric: min over the 8 container symmetries g and relabellings p of
    max_i ( |centre_i(A) - g centre_p(i)(B)| + |fold(theta_i(A) - eps_g theta_p(i)(B))| ),
    centres measured from the container centre (no rescaling)."""
    best = math.inf
    for (m00, m01, m10, m11), eps in SYMS:
        Bg = [(m00 * u + m01 * v, m10 * u + m11 * v, eps * t) for u, v, t in B]
        cost = [[math.hypot(a[0] - b[0], a[1] - b[1]) + abs(fold(a[2] - b[2])) for b in Bg] for a in A]
        # quick lower bound prune
        lb = max(min(r) for r in cost)
        if lb >= best:
            continue
        best = min(best, _bottleneck(cost))
    return best


def distance_fixed(A, B):
    """As distance() but WITHOUT the minimum over container symmetries (relabellings only)."""
    cost = [[math.hypot(a[0] - b[0], a[1] - b[1]) + abs(fold(a[2] - b[2])) for b in B] for a in A]
    return _bottleneck(cost)


# ------------------------------------------------------------------ exact part
def rat_square(x, y, t, D):
    """Rational unit square from float data: half-angle t -> (c, s) exact norm 1."""
    t = fold(t)
    T = F(math.tan(t / 2)).limit_denominator(D)
    c = (1 - T * T) / (1 + T * T)
    s = 2 * T / (1 + T * T)
    return F(x).limit_denominator(D), F(y).limit_denominator(D), c, s


def exact_vertices(q):
    x, y, c, s = q
    return [(x + (a * c - b * s) / 2, y + (a * s + b * c) / 2) for a, b in SIGNS]


def exact_min_gap(qs):
    P = [exact_vertices(q) for q in qs]
    worst, arg = None, None
    for i in range(N):
        for j in range(i + 1, N):
            best = None
            for k in (i, j):
                c, s = qs[k][2], qs[k][3]
                for nx, ny in ((c, s), (-s, c)):
                    a = [nx * x + ny * y for x, y in P[i]]
                    b = [nx * x + ny * y for x, y in P[j]]
                    g = max(min(b) - max(a), min(a) - max(b))
                    if best is None or g > best:
                        best = g
            if worst is None or best < worst:
                worst, arg = best, (i, j)
    return worst, arg, P
