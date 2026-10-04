"""Second, independently coded exact kernel for items (R1)-(R3) of check_witness.py.

    python check_witness_alt.py <witness.json> [--anchored]

Differences from exact_geom.py (deliberately different formulas):
  * chords: each square is a pair of slabs lo <= <p,m> <= hi; the chord of the line
    {<p,n> = t} is obtained by Liang-Barsky clipping of the parametrised line
    p0 + tau*(-n_y, n_x) (no polygon edge crossings are used); the container likewise;
  * octagon vertices: all pairwise intersections of the 8 lines |<v - c, m>| = 1/2,
    m in {(c,s),(-s,c),(c,-s),(s,c)}, that satisfy all 8 constraints (no clipping);
  * G = sum chords - section is sampled at 1/4 and 3/4 of every breakpoint interval
    and extrapolated to both ends (the primary kernel uses 1/3 and 2/3).
"""
import json
import sys
from fractions import Fraction as F

HALF = F(1, 2)


def halfplanes_square(q):
    x, y, c, s = q
    out = []
    for m in ((c, s), (-s, c)):
        cen = m[0] * x + m[1] * y
        out.append((m, cen - HALF, cen + HALF))
    return out  # list of (m, lo, hi): lo <= <p,m> <= hi


def liang_barsky(hps, p0, d):
    """interval of tau with p0 + tau d inside all slabs lo <= <p,m> <= hi."""
    lo_t, hi_t = None, None
    for (m, lo, hi) in hps:
        a = m[0] * p0[0] + m[1] * p0[1]
        b = m[0] * d[0] + m[1] * d[1]
        if b == 0:
            if not (lo < a < hi):
                return None
            continue
        t1 = (lo - a) / b
        t2 = (hi - a) / b
        if t1 > t2:
            t1, t2 = t2, t1
        lo_t = t1 if lo_t is None or t1 > lo_t else lo_t
        hi_t = t2 if hi_t is None or t2 < hi_t else hi_t
    if lo_t is None:
        return None
    if hi_t <= lo_t:
        return None
    return lo_t, hi_t


def line_point(n, t):
    # a point on {<p,n> = t}
    if n[1] != 0:
        return (F(0), t / n[1])
    return (t / n[0], F(0))


def chord_scaled(hps, n, t):
    d = (-n[1], n[0])
    p0 = line_point(n, t)
    r = liang_barsky(hps, p0, d)
    if r is None:
        return F(0)
    # |n|-scaled length = (tau2 - tau1) * |d|^2 ; |d| = |n|
    return (r[1] - r[0]) * (d[0] * d[0] + d[1] * d[1])


def main():
    d = json.load(open(sys.argv[1]))
    L = F(d['L'])
    sq = [(F(q['x']), F(q['y']), F(q['cos']), F(q['sin'])) for q in d['squares']]
    ok = True
    # (R1)
    for (x, y, c, s) in sq:
        w = abs(c) + abs(s)
        ok &= (w / 2 <= x <= L - w / 2) and (w / 2 <= y <= L - w / 2)
    print('  alt (R1) containment:', 'PASS' if ok else 'FAIL')
    # (R2)
    box = [((F(1), F(0)), F(0), L), ((F(0), F(1)), F(0), L)]
    hps = [halfplanes_square(q) for q in sq]
    worst = None
    for n in ((0, 1), (1, 0), (1, 1), (1, -1)):
        n = (F(n[0]), F(n[1]))
        bps = set()
        for (x, y, c, s) in sq:
            for (u, v) in ((HALF, HALF), (-HALF, HALF), (-HALF, -HALF), (HALF, -HALF)):
                p = (x + c * u - s * v, y + s * u + c * v)
                bps.add(p[0] * n[0] + p[1] * n[1])
        for p in ((0, 0), (L, 0), (0, L), (L, L)):
            bps.add(p[0] * n[0] + p[1] * n[1])
        bps = sorted(bps)
        for k in range(len(bps) - 1):
            a, b = bps[k], bps[k + 1]
            vals = []
            for fr in (F(1, 4), F(3, 4)):
                t = a + fr * (b - a)
                g = sum(chord_scaled(h, n, t) for h in hps) - chord_scaled(box, n, t)
                vals.append(g)
            # affine on (a,b): extrapolate from 1/4 and 3/4 to both ends
            ga = vals[0] - (vals[1] - vals[0]) / 2
            gb = vals[1] + (vals[1] - vals[0]) / 2
            for g in (ga, gb):
                if worst is None or g > worst:
                    worst = g
    r2 = worst <= 0
    print('  alt (R2) line budgets: %s (worst %s)' % ('PASS' if r2 else 'FAIL', worst))
    ok &= r2
    # (R3) octagon vertices by brute-force line intersections
    def octv(q):
        x, y, c, s = q
        ms = [(c, s), (-s, c), (c, -s), (s, c)]
        lines = []
        for m in ms:
            cen = m[0] * x + m[1] * y
            lines.append((m, cen + HALF))
            lines.append(((-m[0], -m[1]), -cen + HALF))
        pts = set()
        for i in range(len(lines)):
            for j in range(i + 1, len(lines)):
                (m1, o1), (m2, o2) = lines[i], lines[j]
                det = m1[0] * m2[1] - m1[1] * m2[0]
                if det == 0:
                    continue
                px = (o1 * m2[1] - o2 * m1[1]) / det
                py = (m1[0] * o2 - m2[0] * o1) / det
                if all(mm[0] * px + mm[1] * py <= oo for (mm, oo) in lines):
                    pts.add((px, py))
        return list(pts), [m for m in ms]
    octs = [octv(q) for q in sq]
    bad = 0
    for i in range(len(sq)):
        for j in range(i + 1, len(sq)):
            Pi, Ni = octs[i]
            Pj, Nj = octs[j]
            sep = False
            for m in Ni + Nj:
                a = [p[0] * m[0] + p[1] * m[1] for p in Pi]
                b = [p[0] * m[0] + p[1] * m[1] for p in Pj]
                if max(a) <= min(b) or max(b) <= min(a):
                    sep = True
                    break
            if not sep:
                bad += 1
    r3 = bad == 0
    print('  alt (R3) octagon cores separated: %s (%d unseparated pairs)' % ('PASS' if r3 else 'FAIL', bad))
    ok &= r3
    if '--anchored' in sys.argv:
        r4, w4 = anchored_alt(sq, L, octs)
        print('  alt (R4) anchored chords: %s (min slack %s)' % ('PASS' if r4 else 'FAIL', w4))
        ok &= r4
    print('ALT VERDICT:', 'PASS' if ok else 'FAIL')
    return ok


def octagon_slabs(q):
    x, y, c, s = q
    out = []
    for m in ((c, s), (-s, c), (c, -s), (s, c)):
        cen = m[0] * x + m[1] * y
        out.append((m, cen - HALF, cen + HALF))
    return out


def seg_lb(hps, n, t):
    """(lo, hi) in <p,d>-coordinates of the line {<p,n>=t} inside the slabs, via Liang-Barsky."""
    d = (-n[1], n[0])
    p0 = line_point(n, t)
    r = liang_barsky(hps, p0, d)
    if r is None:
        return None
    base = p0[0] * d[0] + p0[1] * d[1]
    dd = d[0] * d[0] + d[1] * d[1]
    return base + r[0] * dd, base + r[1] * dd


def anchored_alt(sq, L, octs):
    """Independent evaluation of (R4): anchors from the 8-slab description of the octagon,
    chords from the 4-slab description of the square (Liang-Barsky), order conditions
    evaluated at 1/4 and 3/4 of each breakpoint interval and extrapolated."""
    shp = [halfplanes_square(q) for q in sq]
    ohp = [octagon_slabs(q) for q in sq]
    box = [((F(1), F(0)), F(0), L), ((F(0), F(1)), F(0), L)]
    worst = None
    for n in ((0, 1), (1, 0), (1, 1), (1, -1)):
        n = (F(n[0]), F(n[1]))
        bps = set()
        for (x, y, c, s) in sq:
            for (u, v) in ((HALF, HALF), (-HALF, HALF), (-HALF, -HALF), (HALF, -HALF)):
                p = (x + c * u - s * v, y + s * u + c * v)
                bps.add(p[0] * n[0] + p[1] * n[1])
        for (P, _) in octs:
            for p in P:
                bps.add(p[0] * n[0] + p[1] * n[1])
        for p in ((0, 0), (L, 0), (0, L), (L, L)):
            bps.add(p[0] * n[0] + p[1] * n[1])
        bps = sorted(bps)
        for k in range(len(bps) - 1):
            a, b = bps[k], bps[k + 1]
            res = []
            for fr in (F(1, 4), F(3, 4)):
                t = a + fr * (b - a)
                sec = seg_lb(box, n, t)
                items = []
                for i in range(len(sq)):
                    an = seg_lb(ohp[i], n, t)
                    if an is None:
                        continue
                    ch = seg_lb(shp[i], n, t)
                    items.append((an[0], an[1], ch[1] - ch[0], i))
                items.sort()
                sl = []
                if sec is not None:
                    m = len(items)
                    for i in range(m):
                        for j in range(i, m):
                            mid = sum(it[2] for it in items[i + 1:j])
                            if j > i:
                                sl.append(items[j][0] - items[i][1] - mid)
                        sl.append(items[i][0] - sec[0] - sum(it[2] for it in items[:i]))
                        sl.append(sec[1] - items[i][1] - sum(it[2] for it in items[i + 1:]))
                res.append((tuple(it[3] for it in items), sl))
            assert res[0][0] == res[1][0]
            for g1, g3 in zip(res[0][1], res[1][1]):
                ga = g1 - (g3 - g1) / 2
                gb = g3 + (g3 - g1) / 2
                for g in (ga, gb):
                    if worst is None or g < worst:
                        worst = g
    return (worst is None or worst >= 0), worst


if __name__ == '__main__':
    sys.exit(0 if main() else 1)
