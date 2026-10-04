"""A7 (exact): independent recomputation of VOID2.tex Table 2 (Theorem 7 on E1V, E1R).
Own implementation of VOIDBUDGET Lemma 3 (MW), clean triangles, the two inner corners (own frames from
the inscribed boxes of the flat squares), and the five Corollary 5 pockets (parameters as printed in
VOID2 / check_void2.POCKETS; the geometry is rebuilt here from the definitions).  For every charged
piece P_k = R_k minus (T u earlier regions) the certified value |P_k| - min(c_k, |P_k|) is compared with
the exact actual void |P_k| - sum_i |X_i cap P_k| (convex decomposition, no inclusion-exclusion).
Replay: python teams/team-b/runs/20260922-01/struct-void2-adv/adv_e1v_accounting.py
"""
from fractions import Fraction as F
import sys
import time
from adv_kernel import (load_e1v, load_e1r, verts, tan_tilt, SC, inter_area, inter, area, ccw, diff_many,
                        clip_hp, rect, inside_convex, V, fl, admissible)
from adv_regions import (shrunk_triangle, owner_ok, contact_frames, pocket, local_orientation, TAN_TAU)

HW = {'bottom': F(7, 10), 'top': F(6686, 10000), 'left': F(3, 4), 'right': F(6686, 10000)}
POCKETS = [(15, 1, 3, 2, -1, F(1), F(1)), (3, 2, 7, 0, 1, F(1), F(13, 16)), (5, 0, 16, 2, 1, F(1), F(1, 2)),
           (15, 1, 3, 2, 1, F(1), F(1, 8)), (10, 0, 7, 1, -1, F(1), F(11, 16))]
CORNERS = [(6, 9, 1, 1), (16, 12, -1, 1)]
FAIL = []


def check(c, msg):
    if not c:
        FAIL.append(msg)
        print('    FAIL', msg)


# ----------------------------------------------------------------------------- walls (VOIDBUDGET Lemma 3)
def to_b(p, w, L):
    x, y = p
    return {'bottom': (x, y), 'top': (x, L - y), 'left': (y, x), 'right': (y, L - x)}[w]


def from_b(p, w, L):
    x, y = p
    return {'bottom': (x, y), 'top': (x, L - y), 'left': (y, x), 'right': (L - y, x)}[w]


def trapezoid(w, L, h):
    return ccw([from_b(p, w, L) for p in [(F(0), F(0)), (L, F(0)), (L - h, h), (h, h)]])


def chord(P, y):
    """x-interval of the convex polygon P on the line {Y = y} (None if empty)"""
    xs = []
    n = len(P)
    for k in range(n):
        a, b = P[k], P[(k + 1) % n]
        if (a[1] - y) * (b[1] - y) <= 0 and a[1] != b[1]:
            t = (y - a[1]) / (b[1] - a[1])
            xs.append(a[0] + t * (b[0] - a[0]))
        elif a[1] == y:
            xs.append(a[0])
    return (min(xs), max(xs)) if xs else None


def union_len(ints, lo, hi):
    segs = sorted((max(a, lo), min(b, hi)) for a, b in ints if min(b, hi) > max(a, lo))
    tot, cur = F(0), None
    for a, b in segs:
        if cur is None or a > cur[1]:
            if cur:
                tot += cur[1] - cur[0]
            cur = [a, b]
        else:
            cur[1] = max(cur[1], b)
    if cur:
        tot += cur[1] - cur[0]
    return tot


def mw(sq, w, L, h):
    rows = []
    for q in sq:
        P = ccw([to_b(p, w, L) for p in verts(q)])
        b = min(p[1] for p in P)
        if b >= h:
            continue
        S, C = SC(q)
        check(h <= b + C, f'MW hypothesis h <= b + C ({w}, square {q["i"]})')
        check(all(not (P[k][1] == h and P[(k + 1) % 4][1] == h) for k in range(4)),
              f'no edge on y = h ({w}, square {q["i"]})')
        I = chord(P, h)
        below = clip_hp(P, F(0), F(1), h)
        aS = area(below) if len(below) >= 3 else F(0)
        e = max(F(0), h - b - S)
        kap = S / C
        rows.append(dict(i=q['i'], I=I, a=aS, e=e, kap=kap))
    g = (L - 2 * h) - union_len([r['I'] for r in rows], h, L - h)
    dsum = sum(h * (r['I'][1] - r['I'][0]) - r['a'] for r in rows if h <= r['I'][0] and r['I'][1] <= L - h)
    pen = sum(2 * r['kap'] * r['e'] * (h - r['e'] / 2) for r in rows)
    return h * g + dsum - pen


# ----------------------------------------------------------------------------- corners
def inscribed_box(q):
    P = verts(q)
    xs = sorted(p[0] for p in P)
    ys = sorted(p[1] for p in P)
    box = rect(xs[1], xs[2], ys[1], ys[2])
    check(all(inside_convex(z, P) for z in box), f'inscribed box inside square {q["i"]}')
    return xs[1], xs[2], ys[1], ys[2]


def corner(sq, L, i1, i2, sx, sy):
    q1 = next(q for q in sq if q['i'] == i1)
    q2 = next(q for q in sq if q['i'] == i2)
    b1, b2 = inscribed_box(q1), inscribed_box(q2)
    cx = b1[1] if sx == 1 else b1[0]
    cy = b2[3] if sy == 1 else b2[2]

    def loc(p):
        return (sx * (p[0] - cx), sy * (p[1] - cy))

    def glob(z):
        return (cx + sx * z[0], cy + sy * z[1])

    def lrect(b):
        pts = [loc((b[0], b[2])), loc((b[1], b[3]))]
        return (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts))
    r1, r2 = lrect(b1), lrect(b2)
    check(r1[1] == 0 and r2[3] == 0, 'rectangles end on the frame axes')
    w1, beta, p = -r1[0], r1[2], r1[3]
    alpha, qq, w2 = r2[0], r2[1], -r2[2]
    a_s = max(alpha, max(loc(v)[0] for v in verts(q1)), F(0))
    b_s = max(beta, max(loc(v)[1] for v in verts(q2)), F(0))
    # R1* = [-w1,0]x[max(beta,0),p] subset of R1 subset of square i1, R2* likewise
    box = ccw([glob(z) for z in rect(a_s, qq, b_s, p)])
    meet = [q for q in sq if inter_area(verts(q), box) > 0]
    check(all(q['i'] not in (i1, i2) for q in meet), 'holders do not meet the box (repaired hypothesis)')
    ors = [local_orientation(q, sx, sy) for q in meet]
    check(all(o is not None for o in ors), 'every square meeting the box has an orientation')
    c1, s1 = min(ors, key=lambda o: o[1] / o[0])
    c2, s2 = max(ors, key=lambda o: o[1] / o[0])
    check(p >= c1 and qq >= s2, '(a)')
    check(0 <= a_s <= s1 and 0 <= b_s <= c2, '(b)')
    check(b_s * s2 <= w1 * c2 and a_s * c1 <= w2 * s1, '(c)')
    check(a_s + b_s < 1, '(d)')
    Kl = clip_hp(clip_hp(rect(a_s, qq, b_s, p), c1, s1, s1 * c1), c2, s2, s2 * c2)
    K = ccw([glob(z) for z in Kl])
    check(all(0 <= z[0] <= L and 0 <= z[1] <= L for z in K), 'K inside the container')
    check(all(inter_area(verts(q), K) == 0 for q in sq), 'K void on this packing (direct check)')
    return dict(K=K, meet=[q['i'] for q in meet], same=(c1, s1) == (c2, s2), slits=(a_s, b_s), aK=area(K),
                pq=(p, qq), w=(w1, w2))


# ----------------------------------------------------------------------------- charging
def piece_stats(R, earlier, sq):
    pcs = diff_many(R, earlier)
    Pk = sum((area(p) for p in pcs), F(0))
    cov = F(0)
    for p in pcs:
        for q in sq:
            cov += inter_area(verts(q), p)
    return Pk, cov


def account(sq, L, label):
    t = time.time()
    check(admissible(sq, L), f'{label} admissible')
    rows, earlier = [], []
    for w in ('bottom', 'top', 'left', 'right'):
        T = trapezoid(w, L, HW[w])
        b = mw(sq, w, L, HW[w])
        act = area(T) - sum(inter_area(verts(q), T) for q in sq)
        rows.append(('wall', w, b, act))
        earlier.append(T)
    ntri = 0
    for q in sq:
        if tan_tilt(q) <= TAN_TAU:
            continue
        check(owner_ok(q), 'cos t + 4 sin tau < 1')
        S, C = SC(q)
        # beta = sin(min(2t + 2tau, pi/2))/8 ; sin2t = 2SC, cos2t = C^2 - S^2, sin2tau = 128/4097
        s2, c2 = 2 * S * C, C * C - S * S
        st = s2 * F(4095, 4097) + c2 * F(128, 4097)
        ct = c2 * F(4095, 4097) - s2 * F(128, 4097)
        beta = st / 8 if ct > 0 else F(1, 8)
        for k in range(4):
            D, _ = shrunk_triangle(q, k)
            if not all(0 <= p[0] <= L and 0 <= p[1] <= L for p in D):
                continue
            others = [o for o in sq if o is not q and inter_area(verts(o), D) > 0]
            if not all(tan_tilt(o) <= TAN_TAU for o in others):
                continue
            check(inter_area(verts(q), D) == 0, 'owner misses its triangle')
            ck = beta if others else F(0)
            Pk, cov = piece_stats(D, earlier, sq)
            check(cov <= min(ck, Pk), f'triangle {q["i"]}.{k}: covered <= min(c, |P|)')
            rows.append(('tri', f'{q["i"]}.{k}', Pk - min(ck, Pk), Pk - cov))
            earlier.append(D)
            ntri += 1
    for (i1, i2, sx, sy) in CORNERS:
        cr = corner(sq, L, i1, i2, sx, sy)
        Pk, cov = piece_stats(cr['K'], earlier, sq)
        rows.append(('corner', f'{i1}/{i2} meet {cr["meet"]} single={cr["same"]} |K|={fl(cr["aK"])} '
                     f'slits {float(cr["slits"][0]):.2e},{float(cr["slits"][1]):.2e}', Pk, Pk - cov))
        earlier.append(cr['K'])
    frs = contact_frames(sq, F(1, 10))
    for (iY, kY, iX, eX, side, afr, b) in POCKETS:
        fr = next(f for f in frs if (f['Y'], f['kv'], f['X'], f['e']) == (iY, kY, iX, eX))
        amax = (1 - fr['t']) if side == 1 else fr['t']
        quad, ar, m2, g2, ok = pocket(fr, side, afr * amax, b)
        check(ok, f'pocket {iY}.{kY}/{iX}.{eX}: Cor. 5 hypotheses (convex order, |M|<1, g<1, area)')
        check(all(0 <= z[0] <= L and 0 <= z[1] <= L for z in quad), 'pocket inside container')
        X = next(q for q in sq if q['i'] == iX)
        Y = next(q for q in sq if q['i'] == iY)
        check(inter_area(verts(X), quad) == 0 and inter_area(verts(Y), quad) == 0, 'owners miss the pocket')
        ck = (m2 + g2) / 4
        Pk, cov = piece_stats(quad, earlier, sq)
        check(cov <= min(ck, Pk), f'pocket {iY}.{kY}/{iX}.{eX}: covered <= min(c, |P|)')
        delta = float(fr['cdel']) if side == 1 else float(fr['sdel'])
        import math
        rows.append(('pocket', f'{iY}.{kY}/{iX}.{eX}{"+" if side == 1 else "-"} delta={math.degrees(math.acos(delta)):.2f}',
                     Pk - min(ck, Pk), Pk - cov))
        earlier.append(quad)
    void = V * V - 17
    for r in rows:
        check(r[2] <= r[3], f'{label}: certified <= actual for {r[0]} {r[1]}')
    tot_c = sum(r[2] for r in rows)
    tot_a = sum(r[3] for r in rows)
    check(tot_c <= tot_a <= void, 'certified <= actual <= void')
    print(f'    {label}: {ntri} clean triangles charged ({time.time() - t:.0f} s)')
    for kind in ('wall', 'tri', 'corner', 'pocket'):
        rr = [r for r in rows if r[0] == kind]
        if kind in ('corner', 'pocket'):
            for r in rr:
                print(f'      {kind:6s} {r[1]:62s} cert {fl(r[2])} actual {fl(r[3])}')
        print(f'      group {kind:6s} n={len(rr):2d}: certified {fl(sum(r[2] for r in rr))}  actual {fl(sum(r[3] for r in rr))}')
    print(f'      TOTAL certified {fl(tot_c)} ({float(tot_c / void) * 100:.2f}% of {fl(void)}), '
          f'actual in regions {fl(tot_a)}, void in no region {fl(void - tot_a)}')
    return tot_c


if __name__ == '__main__':
    print('A7  Theorem 7 on E1V / E1R, own exact recomputation')
    for label, loader in (('E1V', load_e1v), ('E1R', load_e1r)):
        account(loader(), V, label)
        sys.stdout.flush()
    print('A7 ', 'PASS' if not FAIL else f'FAIL ({len(FAIL)})')
