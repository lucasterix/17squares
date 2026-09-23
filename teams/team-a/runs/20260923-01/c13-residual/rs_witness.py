"""rs_witness.py -- exact witnesses showing that the one-dimensional relaxation RS(m) is NONEMPTY for
the four hard row profiles (Section 6 of C13_RESIDUAL.md): four unit squares with exact rational
rotations and exact rational centre heights satisfying, for every line y = c in every CLOSED band
[ls+d, (l+1)s]:  sum of chords <= gamma + m_l, and the container condition w/2 <= y <= V - w/2.

Exactness: for a convex polygon the horizontal chord length is piecewise linear in c with breaks
only at vertex heights, so the sum is piecewise linear with breaks in the finite set of vertex
heights; checking every break inside the band and both band ends checks the whole closed band.
The discovery of the heights is a float search (HEURISTIC, labelled); the check is exact.
usage: python3 rs_witness.py            (writes rs_witnesses.json, prints RS_WITNESS PASS)
"""
from fractions import Fraction as Fr
import json, math, random
from c13r_kernel import V, s, d, h, gamma, tan_half_deg

def rot_from_tau(tau):
    q = 1 + tau * tau
    return (1 - tau * tau) / q, 2 * tau / q

def verts(y, c, sn):
    # centre (0, y); only heights matter for horizontal chords
    return [(c * u - sn * v, y + sn * u + c * v) for (u, v) in ((Fr(-1, 2), Fr(-1, 2)), (Fr(1, 2), Fr(-1, 2)), (Fr(1, 2), Fr(1, 2)), (Fr(-1, 2), Fr(1, 2)))]

def chord(P, cy):
    xs = []
    n = len(P)
    for i in range(n):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % n]
        if (y1 - cy) * (y2 - cy) < 0:
            xs.append(x1 + (cy - y1) * (x2 - x1) / (y2 - y1))
        elif y1 == cy and y2 != cy:
            xs.append(x1)
    if len(xs) < 2: return Fr(0)
    return max(xs) - min(xs)

def check(m, sq):
    """sq: list of (y, tau).  Returns (ok, min slack)."""
    polys = []
    slack = None
    for (y, tau) in sq:
        c, sn = rot_from_tau(tau)
        w = c + sn
        if not (w / 2 <= y <= V - w / 2): return False, None
        polys.append(verts(y, c, sn))
    for l in range(4):
        a, b = l * s + d, (l + 1) * s
        pts = {a, b} | {p[1] for P in polys for p in P if a < p[1] < b}
        for cy in sorted(pts):
            tot = sum((chord(P, cy) for P in polys), Fr(0))
            sl = gamma + m[l] - tot
            slack = sl if slack is None else min(slack, sl)
            if sl < 0: return False, sl
    return True, slack

def flt_find(m, tau, seed=0, iters=40000):
    """HEURISTIC float search maximising the minimal slack."""
    c = (1 - tau * tau) / (1 + tau * tau); sn = 2 * tau / (1 + tau * tau); w = c + sn
    def fch(u):
        u = abs(u)
        if u <= (c - sn) / 2: return 1 / c
        if u >= w / 2: return 0.0
        return (w / 2 - u) / (sn * c)
    lines = [(l, l * s + d + h * j / 30) for l in range(4) for j in range(31)]
    fV, fg = float(V), float(gamma)
    def minslack(ys):
        ms = min(min(y - w / 2, fV - w / 2 - y) for y in ys)
        for (l, cy) in lines:
            ms = min(ms, fg + m[l] - sum(fch(float(cy) - y) for y in ys))
        return ms
    rnd = random.Random(seed)
    best = None
    for r in range(20):
        ys = sorted(rnd.uniform(0.6, 4.0) for _ in range(4)); cur = minslack(ys); step = 0.2
        for it in range(iters // 20):
            ny = list(ys); i = rnd.randrange(4); ny[i] += rnd.gauss(0, step)
            v = minslack(ny)
            if v >= cur: ys, cur = ny, v
            if it % 400 == 399: step *= 0.7
        if best is None or cur > best[0]: best = (cur, ys)
    return best

def main():
    out = {}
    tau = Fr(1, 10)     # tilt 2 atan(1/10) = 11.42 deg, inside [11.18, 12]
    lo = tan_half_deg(Fr(559, 50))[1]; hi = tan_half_deg(Fr(12))[0]
    assert lo < tau < hi       # so the unsigned tilt lies in (11.18, 12) degrees
    allok = True
    for m in [(0, 1, 1, 1), (1, 1, 1, 0), (0, 1, 2, 0), (0, 2, 1, 0)]:
        fs, ys = flt_find(m, float(tau))
        yq = [Fr(round(y * 10000), 10000) for y in ys]
        ok, sl = check(m, [(y, tau) for y in yq])
        out[''.join(map(str, m))] = {'tau': str(tau), 'heights': [str(y) for y in yq], 'exact_ok': ok,
                                     'min_slack': str(sl) if sl is not None else None, 'float_min_slack': fs}
        print('profile', m, 'float slack %.5f' % fs, 'exact', ok, 'min slack', float(sl) if sl is not None else None,
              [float(y) for y in yq])
        allok &= ok
    json.dump(out, open('rs_witnesses.json', 'w'), indent=1)
    print('RS_WITNESS', 'PASS' if allok else 'FAIL')

if __name__ == '__main__':
    main()
