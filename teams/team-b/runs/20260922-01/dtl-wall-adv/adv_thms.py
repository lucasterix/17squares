"""adv_thms.py -- adversary exact tests of WALL.tex Corollary 4, Theorems 5 and 6, Propositions 8 and 10,
with the independent test adv_core.certified (no producer code).

Usage: python -B adv_thms.py [--quick]

T5   Theorem 5 (axis pair): for random tilts / gap vectors (one wall, corners), membership of sampled
     rational points in the closed-form set int Z u U_e W_e(g_e) u U_{e,f adj} C_ef == adversary test (xy).
T6a  Theorem 6(a): gap 0 at any wall (and corners): every sampled interior point is certified by sd.
T6b  Theorem 6(b): right gap g: sampled points of int Q cap (int Q + g(1,1)) cap (int Q + g(1,-1)) certified by sd.
C4   Corollary 4(iii): at gaps exactly equal to the thresholds (all walls) each type gives its
     container-free set (xy: int Z, sd: int D, oblique: nothing); parallel-pair criterion (B) for sigma/delta
     just below / at 1/w.
C4m  Corollary 4(ii) monotonicity: certified at gaps g' => certified at g <= g' (random pairs).
P8   Proposition 8: for theta_B (gap 23/20) and theta_C (gap 21/20), all sign/wall variants, dense points
     of the facing tip T_e (own exact computation of Q minus (O u Z u D)) are certified; the three other
     tips stay uncertified at sampled points for gaps 7/10 .. 23/20 (the '3/4 of the area' remark).
P10  Proposition 10: wall-side lowest vertex V_b: V_b + (0, eps) certified by xs or xd for g < c - s.
"""
import sys, random, time
from fractions import Fraction as F
from adv_core import (Tilt, tilt_t, certified, subtract, area2, centroid, in_poly_open, in_poly_closed, hull,
                      clip, dot, HALF, lam_segment, cert_par)

E1B = F(38167, 81487)
E1C = F(31041, 93794)
QUICK = '--quick' in sys.argv


def reps(C, S):
    return [(sa * a, sb * b) for (a, b) in ((C, S), (S, C)) for sa in (1, -1) for sb in (1, -1)]


def rot(v):            # J: rotation by +pi/2
    return (-v[1], v[0])


def shiftQ(T, d):
    return [(v[0] + d[0], v[1] + d[1]) for v in T.verts()]


def inter_all(polys):
    P = polys[0]
    for R in polys[1:]:
        for (a, b, c) in [(R[(k + 1) % len(R)][1] - R[k][1], R[k][0] - R[(k + 1) % len(R)][0], None)
                          for k in range(len(R))]:
            pass
    # simple exact intersection by clipping with the half-planes of each polygon
    from adv_core import halfplanes
    P = polys[0]
    for R in polys[1:]:
        for (a, b, c) in halfplanes(R):
            P = clip(P, a, b, c)
            if len(P) < 3:
                return []
    return P if area2(P) > 0 else []


def closed_form_axis(T, gaps, m):
    """Theorem 5 closed form, open set membership."""
    c, s, w = T.c, T.s, T.w
    rho = w / 2 - (c - s) * c * s
    gL, gR, gB, gT = gaps
    Qv = T.verts()
    # int Z
    if T.inQ(m) and abs(m[0]) < rho and abs(m[1]) < rho:
        return True
    walls = {'R': ((1, 0), gR), 'T': ((0, 1), gT), 'L': ((-1, 0), gL), 'B': ((0, -1), gB)}
    for key, (n, g) in walls.items():
        # W_e(g) = int(Q cap (Q + g n)) cap {g - rho < <v,n> < rho}
        v = m
        if T.inQ(v) and T.inQ((v[0] - g * n[0], v[1] - g * n[1])) and g - rho < dot(v, n) < rho:
            return True
    for (e, f) in (('R', 'T'), ('T', 'L'), ('L', 'B'), ('B', 'R')):
        (ne, ge), (nf, gf) = walls[e], walls[f]
        pts = [m, (m[0] - ge * ne[0], m[1] - ge * ne[1]), (m[0] - gf * nf[0], m[1] - gf * nf[1]),
               (m[0] - ge * ne[0] - gf * nf[0], m[1] - ge * ne[1] - gf * nf[1])]
        if all(T.inQ(p) for p in pts):
            return True
    return False


def rand_point_in_Q(T, rnd, den=1000):
    a, b = F(rnd.randrange(-den // 2 + 1, den // 2), den), F(rnd.randrange(-den // 2 + 1, den // 2), den)
    return (T.C * a - T.S * b, T.S * a + T.C * b)


def T5(rnd, n_cases, n_pts):
    bad, tot = 0, 0
    tl = [E1B, E1C, F(1, 16), F(5, 32), F(3, 8)]
    for k in range(n_cases):
        C, S = reps(*tilt_t(tl[k % len(tl)]))[rnd.randrange(8)]
        T = Tilt(C, S)
        d = T.c - T.s
        L = F(93417, 20000)
        tot_g = L - T.w
        pick = lambda: rnd.choice([F(0), d / 50, d / 3, d * F(99, 100), d, 2 * d, tot_g / 2])
        gR, gT = pick(), pick()
        if rnd.random() < 0.5:
            gR = tot_g - gR
        if rnd.random() < 0.5:
            gT = tot_g - gT
        gaps = (tot_g - gR, gR, tot_g - gT, gT)
        for _ in range(n_pts):
            m = rand_point_in_Q(T, rnd, 2000)
            a = closed_form_axis(T, gaps, m)
            b = 'xy' in certified(T, gaps, m, types=['xy'])
            tot += 1
            if a != b:
                bad += 1
                print('  T5 mismatch', (str(C), str(S)), [str(x) for x in gaps], m, a, b)
    print('T5 axis-pair closed form vs independent test: %d points, %d mismatches' % (tot, bad))
    return bad == 0


def T6(rnd, n_pts):
    ok = True
    tot = 0
    for t in (E1B, E1C, F(1, 16), F(3, 8), F(13, 32)):
        for (C, S) in reps(*tilt_t(t)):
            T = Tilt(C, S)
            L = F(3)
            tg = L - T.w
            for gaps in ((tg, F(0), tg / 2, tg / 2), (F(0), tg, tg / 2, tg / 2), (tg / 2, tg / 2, F(0), tg),
                         (tg / 2, tg / 2, tg, F(0)), (F(0), tg, F(0), tg), (tg, F(0), tg, F(0))):
                for _ in range(n_pts):
                    m = rand_point_in_Q(T, rnd, 1000)
                    tot += 1
                    if not T.inQ(m):
                        continue
                    if 'sd' not in certified(T, gaps, m, types=['sd']):
                        ok = False
                        print('  T6a FAIL', (str(C), str(S)), gaps, m)
                # near the vertices too
                for v in T.verts():
                    m = (v[0] * F(999999, 1000000), v[1] * F(999999, 1000000))
                    tot += 1
                    if 'sd' not in certified(T, gaps, m, types=['sd']):
                        ok = False
                        print('  T6a FAIL (near vertex)', (str(C), str(S)), gaps, m)
    print('T6a gap 0 => every interior point certified by the diagonal pair: %d points: %s' % (tot, 'PASS' if ok else 'FAIL'))
    ok2 = True
    tot = 0
    for t in (E1B, E1C, F(1, 16), F(3, 8)):
        for (C, S) in reps(*tilt_t(t)):
            T = Tilt(C, S)
            L = F(3)
            tg = L - T.w
            for g in (F(1, 100), T.s / 2, T.s, F(3, 10)):
                gaps = (tg - g, g, tg / 2, tg / 2)
                R = inter_all([T.verts(), shiftQ(T, (g, g)), shiftQ(T, (g, -g))])
                if not R:
                    continue
                cen = centroid(R)
                pts = [cen] + [(v[0] + (cen[0] - v[0]) * F(1, 10 ** 6), v[1] + (cen[1] - v[1]) * F(1, 10 ** 6)) for v in R]
                for m in pts:
                    tot += 1
                    if 'sd' not in certified(T, gaps, m, types=['sd']):
                        ok2 = False
                        print('  T6b FAIL', (str(C), str(S)), g, m)
    print('T6b right gap g: int Q cap (int Q+g(1,1)) cap (int Q+g(1,-1)) certified by sd: %d points: %s' % (
        tot, 'PASS' if ok2 else 'FAIL'))
    return ok and ok2


def C4(rnd, n_pts):
    ok = True
    tot = 0
    for t in (E1B, E1C, F(1, 16), F(5, 32), F(3, 8)):
        for (C, S) in reps(*tilt_t(t)):
            T = Tilt(C, S)
            c, s, w = T.c, T.s, T.w
            rho = w / 2 - (c - s) * c * s
            rd = c - s * (c * c - s * s)
            L = F(8)
            tg = L - w
            thr = {'xy': (c - s, c - s, c - s, c - s), 'sd': (2 * s,) * 4,
                   'xs': (c - s, c - s, w, w), 'xd': (c - s, c - s, w, w),
                   'ys': (w, w, c - s, c - s), 'yd': (w, w, c - s, c - s)}
            for ty, (a1, a2, a3, a4) in thr.items():
                gaps = (a1, tg - a1, a3, tg - a3) if rnd.random() < 0.5 else (tg - a2, a2, tg - a4, a4)
                for _ in range(n_pts):
                    m = rand_point_in_Q(T, rnd, 1000)
                    if not T.inQ(m):
                        continue
                    tot += 1
                    got = ty in certified(T, gaps, m, types=[ty])
                    if ty == 'xy':
                        exp = abs(m[0]) < rho and abs(m[1]) < rho
                    elif ty == 'sd':
                        exp = abs(m[0] + m[1]) < rd and abs(m[0] - m[1]) < rd
                    else:
                        exp = False
                    if got != exp:
                        ok = False
                        print('  C4 FAIL', ty, (str(C), str(S)), gaps, m, got, exp)
            # parallel pair criterion: sigma segment length sqrt2*(min(gR,gB)+min(gL,gT)) vs sqrt2/w
            for (eps, expect) in ((F(-1, 10 ** 6), True), (F(0), False), (F(1, 10 ** 6), False)):
                ssum = 1 / w + eps
                gR, gB = ssum / 3, tg / 2
                gL, gT = tg - gR, ssum - gR
                gaps = (gL, gR, tg - gT, gT)
                e1, e2 = lam_segment(gaps, 's')
                mid = ((e1[0] + e2[0]) / 2, (e1[1] + e2[1]) / 2)
                got = cert_par(T, gaps, mid, 's')
                tot += 1
                if got != expect:
                    ok = False
                    print('  C4(B) FAIL', (str(C), str(S)), eps, got)
    print('C4 thresholds (container-free value at the thresholds; parallel criterion 1/w): %d tests: %s' % (
        tot, 'PASS' if ok else 'FAIL'))
    # monotonicity
    okm = True
    totm = 0
    for _ in range(40 if not QUICK else 10):
        C, S = reps(*tilt_t(rnd.choice([E1B, E1C, F(5, 32)])))[rnd.randrange(8)]
        T = Tilt(C, S)
        L = F(3)
        tg = L - T.w
        g2 = [tg * F(rnd.randrange(0, 101), 100) for _ in range(2)]
        g1 = [g * F(rnd.randrange(0, 101), 100) for g in g2]
        G2 = (tg - g2[0], g2[0], tg - g2[1], g2[1])
        G1 = (tg - g1[0], g1[0], tg - g1[1], g1[1])           # right/top smaller, left/bottom larger
        # componentwise smaller only in right/top; compare via a vector smaller in EVERY component:
        # shrink L instead: same right/top gaps, smaller left/bottom
        for _ in range(8):
            m = rand_point_in_Q(T, rnd, 1000)
            a = certified(T, G2, m)
            if a:
                G1b = (G2[0] * F(1, 2), g1[0], G2[2] * F(1, 2), g1[1])
                b = certified(T, G1b, m)
                totm += 1
                if not b:
                    okm = False
                    print('  C4m FAIL', m, G2, G1b)
    print('C4m monotonicity (certified at g2 => certified at g1 <= g2 componentwise): %d tests: %s' % (
        totm, 'PASS' if okm else 'FAIL'))
    return ok and okm


def tips(T):
    """own exact computation: convex pieces of Q minus (O u Z u D) (closure), relative coordinates."""
    c, s, w = T.c, T.s, T.w
    rho = w / 2 - (c - s) * c * s
    rd = c - s * (c * c - s * s)
    Qv = T.verts()
    Z = Qv
    for (a, b) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        Z = clip(Z, a, b, rho)
    D = Qv
    for (a, b) in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
        D = clip(D, a, b, rd)
    O = Qv
    C, S = T.C, T.S
    for (a, b) in ((C, -S), (S, C)):
        for sg in (1, -1):
            O = clip(O, sg * a, sg * b, HALF)
    reg = [Qv]
    for P in (O, Z, D):
        reg = subtract(reg, hull(P))
    return reg, rho


def P8(rnd):
    ok = True
    tot = 0
    other_cert = 0
    for (t, G) in ((E1B, F(23, 20)), (E1C, F(21, 20))):
        for (C, S) in reps(*tilt_t(t)):
            T = Tilt(C, S)
            reg, rho = tips(T)
            L = F(10)
            tg = L - T.w
            for (wall, n) in (('R', (1, 0)), ('T', (0, 1)), ('L', (-1, 0)), ('B', (0, -1))):
                gaps = {'R': (tg - G, G, tg / 2, tg / 2), 'L': (G, tg - G, tg / 2, tg / 2),
                        'T': (tg / 2, tg / 2, tg - G, G), 'B': (tg / 2, tg / 2, G, tg - G)}[wall]
                facing = [R for R in reg if min(dot(v, n) for v in R) > F(1, 4)]
                assert facing and all(min(dot(v, n) for v in R) >= rho for R in facing)
                for R in facing:
                    cen = centroid(R)
                    pts = [cen]
                    for v in R:
                        for lam in (F(1, 100), F(1, 10 ** 6)):
                            pts.append((v[0] + (cen[0] - v[0]) * lam, v[1] + (cen[1] - v[1]) * lam))
                    for _ in range(6 if QUICK else 25):
                        wts = [F(rnd.randrange(1, 1000)) for _ in R]
                        sw = sum(wts)
                        pts.append((sum(wt * v[0] for wt, v in zip(wts, R)) / sw, sum(wt * v[1] for wt, v in zip(wts, R)) / sw))
                    for m in pts:
                        tot += 1
                        if not certified(T, gaps, m):
                            ok = False
                            print('  P8 FAIL facing tip point not certified', (str(C), str(S)), wall, m)
                # other tips at gaps 7/10 and G: centroids must stay uncertified (3/4 remark)
                for g in (F(7, 10), G):
                    gg = {'R': (tg - g, g, tg / 2, tg / 2), 'L': (g, tg - g, tg / 2, tg / 2),
                          'T': (tg / 2, tg / 2, tg - g, g), 'B': (tg / 2, tg / 2, g, tg - g)}[wall]
                    for R in reg:
                        if min(dot(v, n) for v in R) > F(1, 4):
                            continue
                        cen = centroid(R)
                        if certified(T, gg, cen):
                            other_cert += 1
    print('P8 facing tip certified at gap 23/20 (theta_B) / 21/20 (theta_C), all 8 tilt reps x 4 walls: %d points: %s;'
          ' other-tip centroids certified at gaps 7/10, G: %d' % (tot, 'PASS' if ok else 'FAIL', other_cert))
    return ok


def P10():
    ok = True
    tot = 0
    for t in (E1B, E1C, F(1, 16), F(3, 8)):
        for (C, S) in reps(*tilt_t(t)):
            T = Tilt(C, S)
            vb = min(T.verts(), key=lambda v: v[1])
            if not vb[0] > 0:
                continue                         # mirror class: not claimed
            L = F(3)
            tg = L - T.w
            d = T.c - T.s
            for g in (F(0), d / 100, d / 2, d * F(99, 100)):
                gaps = (tg - g, g, tg / 2, tg / 2)
                # the claim is a closure statement: some eps > 0 works; test a decreasing sequence and
                # require the smallest to pass (report larger-eps misses separately, they are not failures)
                res = []
                for eps in (F(1, 10 ** 4), F(1, 10 ** 7), F(1, 10 ** 10)):
                    m = (vb[0], vb[1] + eps)
                    res.append(bool(certified(T, gaps, m, types=['xs', 'xd'])))
                tot += 1
                if not res[-1]:
                    ok = False
                    print('  P10 FAIL', (str(C), str(S)), g, res)
                elif not all(res):
                    print('  P10 note: larger eps not certified', (str(C), str(S)), str(g), res)
            # mirror class (not claimed): report whether the vertex is in the closure anyway at g = d/2
            # (the producer reports it recedes); informational only
    print('P10 wall-side lowest vertex: V_b + (0, eps) certified by an {x, diagonal} pair for g < c - s: %d points: %s' % (
        tot, 'PASS' if ok else 'FAIL'))
    return ok


def main():
    rnd = random.Random(17)
    t0 = time.time()
    r = [T5(rnd, 30 if not QUICK else 8, 60 if not QUICK else 20)]
    print('  [%.0fs]' % (time.time() - t0), flush=True)
    r.append(T6(rnd, 6 if not QUICK else 2))
    print('  [%.0fs]' % (time.time() - t0), flush=True)
    r.append(C4(rnd, 15 if not QUICK else 5))
    print('  [%.0fs]' % (time.time() - t0), flush=True)
    r.append(P8(rnd))
    print('  [%.0fs]' % (time.time() - t0), flush=True)
    r.append(P10())
    print('ADV THMS VERDICT:', 'ALL PASS' if all(r) else 'FAILURES')


if __name__ == '__main__':
    main()
