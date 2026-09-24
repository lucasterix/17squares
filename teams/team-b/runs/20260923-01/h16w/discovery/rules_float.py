"""DISCOVERY ONLY (floats).  Float prototype of the (D, Z) rule system of H16W.tex.

Given L = V, a width bound w1 and a pair (D, Z) (D an open disk of radius 1/2 with centre p,
Z a closed unit square with centre c and angle th, or a second disk), report which of the
necessary conditions of H16W.tex is violated (sampling-based, so a reported survivor may
still violate a rule at unsampled points; a reported violation is a genuine float violation):

  C    containment / D and int Z disjoint
  G    grid defect budget: int Z u D holds no two compatible grid points (both families)
  V1   vertical lines x in U T_k: |chord_D| + |chord_Z| <= L - 3
  V2   vertical lines: no two compatible 'forced non-full' tight abscissae
  H1, H2  the same for horizontal lines (tight ordinates)

usage: python rules_float.py demo
"""
import math
import random
import sys

V = 11689 / 2500


class Setup:
    def __init__(self, w1, L=V, ns=9, nl=48):
        self.L = L
        self.w1 = w1
        self.A = w1 - (w1 * w1 - 1) / 2
        self.l = 1 + w1 - w1 * w1
        self.T = [(L - self.A - (4 - k) * self.l, self.A + (k - 1) * self.l) for k in range(1, 5)]
        self.A0 = [(L - 5 + k, float(k)) for k in range(1, 5)]
        self.delta = 2 * self.A + 3 * self.l - L
        self.ns = ns
        self.nl = nl
        # offset sample grids (shared by all labels)
        self.soff = [self.T[0][0] + (i + 0.5) / ns * self.delta for i in range(ns)]      # tight offsets
        self.roff = [L - 4 + (i + 0.5) / ns * (5 - L) for i in range(ns)]              # loose offsets
        self.loff = [self.T[0][0] + (i + 0.5) / nl * self.delta for i in range(nl)]      # line offsets

    def tight(self, k, i, grid):   # k 0-based
        return grid[i] + k * self.l

    def loose(self, k, i):
        return self.roff[i] + k


# ------------------------------------------------------------------ objects
def disk(x, y):
    return ('disk', x, y)


def sq(x, y, th):
    return ('sq', x, y, math.cos(th), math.sin(th))


def inside(o, x, y, eps=0.0):
    """strictly inside by margin eps"""
    if o[0] == 'disk':
        return (x - o[1]) ** 2 + (y - o[2]) ** 2 < (0.5 - eps) ** 2
    _, cx, cy, c, s = o
    rx, ry = x - cx, y - cy
    return abs(rx * c + ry * s) < 0.5 - eps and abs(-rx * s + ry * c) < 0.5 - eps


def vchord(o, x):
    """open chord {y : (x,y) in interior} as (lo, hi) or None"""
    if o[0] == 'disk':
        d = 0.25 - (x - o[1]) ** 2
        if d <= 0:
            return None
        h = math.sqrt(d)
        return (o[2] - h, o[2] + h)
    _, cx, cy, c, s = o
    rx = x - cx
    lo, hi = -math.inf, math.inf
    # |rx c + ry s| < 1/2 and |-rx s + ry c| < 1/2, ry = y - cy
    for a, b in ((s, rx * c), (c, -rx * s)):
        if abs(a) < 1e-15:
            if abs(b) >= 0.5:
                return None
            continue
        t1, t2 = (-0.5 - b) / a, (0.5 - b) / a
        if t1 > t2:
            t1, t2 = t2, t1
        lo, hi = max(lo, t1), min(hi, t2)
    if lo >= hi:
        return None
    return (cy + lo, cy + hi)


def transpose(o):
    if o[0] == 'disk':
        return ('disk', o[2], o[1])
    _, cx, cy, c, s = o
    # reflection in y = x maps angle th to pi/2 - th; the square is the same as angle -th
    return ('sq', cy, cx, c, -s)


def obj_dist_ok(D, Z):
    """D and int Z disjoint"""
    px, py = D[1], D[2]
    if Z[0] == 'disk':
        return (px - Z[1]) ** 2 + (py - Z[2]) ** 2 >= 1
    _, cx, cy, c, s = Z
    rx, ry = px - cx, py - cy
    du = max(abs(rx * c + ry * s) - 0.5, 0)
    dv = max(abs(-rx * s + ry * c) - 0.5, 0)
    return du * du + dv * dv >= 0.25


def contained(o, L):
    if o[0] == 'disk':
        return 0.5 <= o[1] <= L - 0.5 and 0.5 <= o[2] <= L - 0.5
    _, cx, cy, c, s = o
    w = abs(c) + abs(s)
    return w / 2 <= cx <= L - w / 2 and w / 2 <= cy <= L - w / 2


# ------------------------------------------------------------------ G rule
REL = {}


def rel(k, k2):
    return '>' if k < k2 else ('<' if k > k2 else '=')


def compatible_exists(P1, P2, r1, r2):
    """P1, P2: sets of (i,j); need (i,j) in P1, (i2,j2) in P2 with i r1 i2 and j r2 j2"""
    for (i2, j2) in P2:
        for (i, j) in P1:
            if (r1 == '>' and i > i2 or r1 == '<' and i < i2 or r1 == '=' and i == i2) and \
               (r2 == '>' and j > j2 or r2 == '<' and j < j2 or r2 == '=' and j == j2):
                return True
    return False


def grid_points(S, objs, family, eps=0.0):
    """dict label -> set of (i,j) sample indices of points in the union of objs"""
    out = {}
    ns = S.ns
    for k in range(4):
        for m in range(4):
            pts = set()
            for i in range(ns):
                for j in range(ns):
                    if family == 'TL':
                        x, y = S.tight(k, i, S.soff), S.loose(m, j)
                    else:
                        x, y = S.loose(k, i), S.tight(m, j, S.soff)
                    if any(inside(o, x, y, eps) for o in objs):
                        pts.add((i, j))
            if pts:
                out[(k, m)] = pts
    return out


def g_violation(S, objs, eps=0.0):
    for family in ('TL', 'LT'):
        gp = grid_points(S, objs, family, eps)
        labs = list(gp)
        for a in range(len(labs)):
            for b in range(a + 1, len(labs)):
                (k, m), (k2, m2) = labs[a], labs[b]
                if compatible_exists(gp[labs[a]], gp[labs[b]], rel(k, k2), rel(m, m2)):
                    return 'G-%s %s~%s' % (family, labs[a], labs[b])
    return None


# ------------------------------------------------------------------ line rules
def line_violation(S, D, Z, eps=0.0, tag='V'):
    L = S.L
    forced = [[False] * S.nl for _ in range(4)]
    for k in range(4):
        for i in range(S.nl):
            x = S.tight(k, i, S.loff)
            cd, cz = vchord(D, x), vchord(Z, x)
            ld = (cd[1] - cd[0]) if cd else 0.0
            lz = (cz[1] - cz[0]) if cz else 0.0
            if ld + lz > L - 3 + eps:
                return '%s1 k=%d x=%.5f' % (tag, k + 1, x)
            f = ld + lz > L - 4 + eps
            for ch in (cd, cz):
                if ch and not f:
                    for (a, b) in S.A0:
                        if ch[0] < b - eps and ch[1] > a + eps:
                            f = True
                            break
            forced[k][i] = f
    for k in range(4):
        for k2 in range(k + 1, 4):
            # compatible iff offset(k) > offset(k2)
            mx_hi = [i for i in range(S.nl) if forced[k][i]]
            lo2 = [i for i in range(S.nl) if forced[k2][i]]
            if mx_hi and lo2 and max(mx_hi) > min(lo2):
                return '%s2 k=%d,%d' % (tag, k + 1, k2 + 1)
    return None


def violation(S, D, Z, eps=0.0):
    L = S.L
    if not contained(D, L) or not contained(Z, L):
        return 'C-contain'
    if not obj_dist_ok(D, Z):
        return 'C-overlap'
    r = line_violation(S, D, Z, eps, 'V')
    if r:
        return r
    r = line_violation(S, transpose(D), transpose(Z), eps, 'H')
    if r:
        return r
    r = g_violation(S, [D, Z], eps)
    if r:
        return r
    return None


def random_config(S, rng, zdisk=False):
    L = S.L
    p = (0.5 + rng.random() * (L - 1), 0.5 + rng.random() * (L - 1))
    D = disk(*p)
    if zdisk:
        Z = disk(0.5 + rng.random() * (L - 1), 0.5 + rng.random() * (L - 1))
    else:
        th = (rng.random() - 0.5) * math.pi / 2
        w = abs(math.cos(th)) + abs(math.sin(th))
        Z = sq(w / 2 + rng.random() * (L - w), w / 2 + rng.random() * (L - w), th)
    return D, Z


def demo():
    for w1 in (1.0, 1.029):
        S = Setup(w1)
        print('w1 =', w1, 'delta = %.6f' % S.delta, 'T =', [(round(a, 5), round(b, 5)) for a, b in S.T])
        # witness A viewed in [0,V]^2 (two disks): must survive
        D = disk(1.5, 1.5)
        Z = disk(2 + 259 / 1250, 2 + 259 / 1250)
        print('  witness A (two disks) at L=V:', violation(S, D, Z))
        # cross-type: Z axis at the hole, D at its junction
        D = disk(2.338, 2.338)
        Z = sq(1.5, 1.5, 0.0)
        print('  Z axis at [1,2]^2, D at (2.338,2.338):', violation(S, D, Z))


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'demo':
        demo()
