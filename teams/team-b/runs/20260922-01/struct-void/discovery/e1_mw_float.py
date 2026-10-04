"""DISCOVERY ONLY (floats). Not evidence.
Mixed-wall bound MW_w(h) = h*g + sum_{apex inside window} d_i - 2*sum kappa_i*e_i*(h - e_i/2)
versus the actual trapezoid void, per wall, for the rational E1 packing at V; scan h.
Then total = sum_w MW_w + triangle term (clean shrunken triangles outside the trapezoids).
"""
import json, os, math, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import e1_budget_float as B  # noqa  (runs its report once; fine for discovery)

L = B.L; P = B.P; SQ = B.SQ


def to_bottom(p, wall):
    x, y = p
    if wall == 'bottom': return (x, y)
    if wall == 'top': return (L - x, L - y)
    if wall == 'left': return (L - y, x)   # rotate so that left wall becomes bottom
    if wall == 'right': return (y, L - x)


def section(poly, y):
    xs = []
    n = len(poly)
    for k in range(n):
        (x1, y1), (x2, y2) = poly[k], poly[(k + 1) % n]
        if (y1 - y) * (y2 - y) <= 0 and y1 != y2:
            t = (y - y1) / (y2 - y1); xs.append(x1 + t * (x2 - x1))
    return (min(xs), max(xs)) if xs else None


def mw(wall, h):
    polys = [[to_bottom(p, wall) for p in P[i]] for i in range(17)]
    W = (h, L - h)
    ints = []; dsum = 0; err = 0
    for i, pol in enumerate(polys):
        b = min(p[1] for p in pol)
        if b >= h: continue
        c, s = SQ[i][2], SQ[i][3]
        S = min(abs(c), abs(s)); C = max(abs(c), abs(s))
        assert h <= b + C + 1e-12
        I = section(pol, h)
        ints.append(I)
        strip = [(-1, -1), (L + 1, -1), (L + 1, h), (-1, h)]
        ar = B.area(B.clip(pol, strip))
        if I[0] >= W[0] and I[1] <= W[1]:
            dsum += max(0.0, h * (I[1] - I[0]) - ar)
        if h - b > S:
            kap = S / C; e = h - b - S
            err += 2 * kap * e * (h - e / 2)
    # uncovered measure of W minus union of ints
    segs = sorted((max(a, W[0]), min(bb, W[1])) for a, bb in ints if min(bb, W[1]) > max(a, W[0]))
    cov = 0; cur = None
    for a, bb in segs:
        if cur is None or a > cur[1]:
            if cur: cov += cur[1] - cur[0]
            cur = [a, bb]
        else:
            cur[1] = max(cur[1], bb)
    if cur: cov += cur[1] - cur[0]
    g = (W[1] - W[0]) - cov
    trap = [to_bottom(p, wall) for p in []]
    # actual trapezoid void
    T = [(0, 0), (L, 0), (L - h, h), (h, h)]
    act = (L - h) * h - sum(B.area(B.clip(pol, T)) for pol in polys)
    return h * g + dsum - err, act, g, dsum, err


if __name__ == '__main__':
    for wall in ('bottom', 'top', 'left', 'right'):
        best = None
        for k in range(20, 100):
            h = k / 100
            try:
                lb, act, g, d, e = mw(wall, h)
            except AssertionError:
                continue
            if best is None or lb > best[1]: best = (h, lb, act)
        lb, act, g, d, e = mw(wall, 0.6686)
        print(f'{wall:6s} h*: MW={lb:.4f} actual={act:.4f} (g={g:.4f}, d={d:.4f}, err={e:.4f}); best h={best[0]} MW={best[1]:.4f} act={best[2]:.4f}')
