"""adv_extra.py -- further adversary exact tests of WALL.tex (dtl-wall-adv, round 20260922-01).
Stdlib only, exact Fractions, never -O.  Imports only the adversary's own adv_core / adv_thms helpers.

Usage: python -B adv_extra.py [--quick]

X1  Theorem 3, direction '<=' FROM THE DEFINITION, non-strict AND strict: for random tilts / containers /
    centres / points, every rule type that the independent test says certifies m is turned into an explicit
    rule (plateau windows at the witness z0; for parallel pairs the two lines at xi_u(c) -+ p_u), whose
    validity is re-checked from the definition (hypothesis polygon clipped from Cont, all vertices inside
    p + int Q, chords of the actual square computed directly).  Strict variant: windows enlarged to
    X = p_u + eps (the strict hypothesis chi > chi(X) has the OPEN window |r| < X); validity of the closed
    enlarged window implies validity of the strict rule; we search eps = p_u / 2^j.
X2  Theorem 5 polygon identities: area(cl W_R(g) minus Z) = 0 for g >= c - s (exact), > 0 just below
    (sharpness, informational); area(cl C_RT minus cl W_T) = 0 if g_R >= c - s.
X3  Theorem 5 targeted: interior points (centroid, near-vertex) of every closed-form piece are certified
    by the axis pair; interior points of every piece of Q minus the closed-form union are not.
X4  Theorem 6(a) explicit rules FROM THE DEFINITION for all four walls (and corners): lines
    l_sigma(xi_sigma(c) +- s), l_delta(xi_delta(c) +- s) with plateau thresholds certify random interior
    points; the hypothesis polygon inside Cont is the single point c.
X5  Proposition 8 remark ('exactly the facing tip is gained'): dense points of the three non-facing tips are
    NOT certified at gaps 7/10, 4/5, 9/10, 1, 11/10, 23/20 (theta_B), 21/20 (theta_C) (exact at the
    sampled points; not a region proof).
X6  Summary item 2 ('oblique pairs certify tips facing a wall up to gaps ~ cos a + sin a'): at right gap
    g = w * 99/100 some facing-tip point is certified by an oblique pair; at g = w none (Cor 4(iii)).
"""
import sys, random, time
from fractions import Fraction as F
from adv_core import (Tilt, tilt_t, certified, cert_pair, subtract, area2, centroid, in_poly_open, hull, clip,
                      dot, DIR, HALF, PAIRS, lam_segment, rule_valid_and_certifies, halfplanes,
                      verify_window_lemma)
from adv_thms import reps, tips, E1B, E1C

QUICK = '--quick' in sys.argv


def rand_point_in_Q(T, rnd, den=1000):
    a, b = F(rnd.randrange(-den // 2 + 1, den // 2), den), F(rnd.randrange(-den // 2 + 1, den // 2), den)
    return (T.C * a - T.S * b, T.S * a + T.C * b)


def explicit_lines(T, c_abs, gaps, m, ty, X=None):
    """explicit rule lines [(u, t, X)] for rule type ty certifying relative point m (non-strict plateau
    windows unless X (dict u -> half-width) is given)."""
    if ty[0] == 'P':
        u = ty[1]
        k = dot(c_abs, DIR[u])
        pu = T.pl[u]
        Xu = pu if X is None else X[u]
        return [(u, k - pu, Xu), (u, k + pu, Xu)]
    u, v = ty[0], ty[1]
    ok, z0 = cert_pair(T, gaps, m, u, v, want_witness=True)
    assert ok
    Xu = T.pl[u] if X is None else X[u]
    Xv = T.pl[v] if X is None else X[v]
    return [(u, dot(c_abs, DIR[u]) + dot(z0, DIR[u]), Xu), (v, dot(c_abs, DIR[v]) + dot(z0, DIR[v]), Xv)]


def X1(rnd, n_cases, n_pts):
    tl = [E1B, E1C, F(1, 16), F(5, 32), F(1, 4), F(3, 8), F(13, 32)]
    tot = {'nonstrict': 0, 'strict': 0}
    bad = 0
    maxj = 0
    for k in range(n_cases):
        C, S = reps(*tilt_t(tl[k % len(tl)]))[rnd.randrange(8)]
        T = Tilt(C, S)
        verify_window_lemma(T)
        L = rnd.choice([F(2829, 1000), F(3), F(93417, 20000)])
        tg = L - T.w
        menu = [F(0), F(1, 10 ** 6), (T.c - T.s) / 3, T.c - T.s, T.s, 2 * T.s, T.w * F(99, 100), F(937, 1000),
                1 / T.w / 2]
        def pick():
            g = rnd.choice(menu)
            return g if g <= tg else tg * F(rnd.randrange(0, 101), 100)
        gL, gB = pick(), pick()
        if rnd.random() < 0.5:
            gL = tg - gL
        if rnd.random() < 0.5:
            gB = tg - gB
        gaps = (gL, tg - gL, gB, tg - gB)
        c_abs = (gL + T.w / 2, gB + T.w / 2)
        for _ in range(n_pts):
            m = rand_point_in_Q(T, rnd, 400)
            types = certified(T, gaps, m)
            p = (c_abs[0] + m[0], c_abs[1] + m[1])
            for ty in types:
                lines = explicit_lines(T, c_abs, gaps, m, ty)
                ok, H = rule_valid_and_certifies(T, L, c_abs, lines, p)
                tot['nonstrict'] += 1
                if not ok:
                    bad += 1
                    print('  X1 FAIL non-strict', (str(C), str(S)), [str(g) for g in gaps], m, ty, H)
                    continue
                # strict variant
                found = False
                for j in range(1, 80):
                    X = {u: T.pl[u] + T.pl[u] / 2 ** j for u in 'xysd'}
                    if any(X[u] >= T.qs[u] for u in 'xysd'):
                        continue
                    ln = explicit_lines(T, c_abs, gaps, m, ty, X)
                    ok2, H2 = rule_valid_and_certifies(T, L, c_abs, ln, p)
                    if ok2:
                        # the actual square lies strictly inside every enlarged window (strict hypothesis)
                        assert all(abs(dot(c_abs, DIR[u]) - t) < Xu for (u, t, Xu) in ln)
                        found = True
                        maxj = max(maxj, j)
                        break
                tot['strict'] += 1
                if not found:
                    bad += 1
                    print('  X1 FAIL strict (no eps up to 2^-79)', (str(C), str(S)), m, ty)
    print('X1 Thm 3 "<=" from the definition: %d non-strict rules, %d strict rules (max j = %d): %s' % (
        tot['nonstrict'], tot['strict'], maxj, 'PASS' if bad == 0 else '%d FAIL' % bad))
    return bad == 0


def shiftP(P, d):
    return [(v[0] + d[0], v[1] + d[1]) for v in P]


def inter(P, R):
    out = P
    for (a, b, c) in halfplanes(R):
        out = clip(out, a, b, c)
        if len(out) < 3:
            return []
    return out if area2(out) > 0 else []


def slab(P, n, lo, hi):
    P = clip(P, n[0], n[1], hi)
    return clip(P, -n[0], -n[1], -lo)


def W_poly(T, g, n):
    """closure of W_e(g) for the wall with outer normal n (axis unit vector)."""
    c, s, w = T.c, T.s, T.w
    rho = w / 2 - (c - s) * c * s
    Qv = T.verts()
    P = inter(Qv, shiftP(Qv, (g * n[0], g * n[1])))
    if not P:
        return []
    P = slab(P, n, g - rho, rho)
    return P if len(P) >= 3 and area2(P) > 0 else []


def C_poly(T, ge, ne, gf, nf):
    Qv = T.verts()
    P = Qv
    for d in ((ge * ne[0], ge * ne[1]), (gf * nf[0], gf * nf[1]), (ge * ne[0] + gf * nf[0], ge * ne[1] + gf * nf[1])):
        P = inter(P, shiftP(Qv, d))
        if not P:
            return []
    return P


def Z_poly(T):
    c, s, w = T.c, T.s, T.w
    rho = w / 2 - (c - s) * c * s
    P = T.verts()
    for (a, b) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        P = clip(P, a, b, rho)
    return P


def area_minus(P, Ms):
    reg = [P] if P else []
    for M in Ms:
        if M:
            reg = subtract(reg, hull(M))
    return sum(area2(R) for R in reg)


def X2():
    ok = True
    lines = []
    for t in (E1B, E1C, F(1, 16), F(5, 32), F(3, 8), F(13, 32)):
        for (C, S) in reps(*tilt_t(t)):
            T = Tilt(C, S)
            d = T.c - T.s
            Z = Z_poly(T)
            for g in (d, d * F(3, 2), 2 * d, d + F(1, 10 ** 9)):
                a = area_minus(W_poly(T, g, (1, 0)), [Z])
                if a != 0:
                    ok = False
                    print('  X2 FAIL W_R(g) not inside Z at g >= c - s', (str(C), str(S)), g)
            below = area_minus(W_poly(T, d * F(999, 1000), (1, 0)), [Z])
            if not below > 0:
                lines.append('  X2 note: W_R(0.999(c-s)) adds no area beyond Z at %s' % ((str(C), str(S)),))
            for gR in (d, 2 * d):
                for gT in (F(0), d / 3, d * F(99, 100)):
                    a = area_minus(C_poly(T, gR, (1, 0), gT, (0, 1)), [W_poly(T, gT, (0, 1))])
                    if a != 0:
                        ok = False
                        print('  X2 FAIL C_RT not inside W_T for g_R >= c - s', (str(C), str(S)), gR, gT)
    for l in lines:
        print(l)
    print('X2 Thm 5 polygon identities (W_e in Z for g >= c-s; C_ef in W_f for g_e >= c-s; sharp below): %s' % (
        'PASS' if ok else 'FAIL'))
    return ok


def near_pts(P, lams=(F(1, 10 ** 6), F(1, 100))):
    cen = centroid(P)
    pts = [cen]
    for v in P:
        for lam in lams:
            pts.append((v[0] + (cen[0] - v[0]) * lam, v[1] + (cen[1] - v[1]) * lam))
    return pts


def X3(rnd, n_cases):
    ok = True
    tot_s = tot_c = 0
    tl = [E1B, E1C, F(1, 16), F(5, 32), F(3, 8)]
    for k in range(n_cases):
        C, S = reps(*tilt_t(tl[k % len(tl)]))[rnd.randrange(8)]
        T = Tilt(C, S)
        d = T.c - T.s
        L = F(3)
        tg = L - T.w
        pick = lambda: rnd.choice([F(0), d / 50, d / 3, d * F(99, 100), d])
        gR, gT = pick(), pick()
        gL, gB = tg - gR, tg - gT
        if rnd.random() < 0.5:
            gL, gR = gR, gL
        if rnd.random() < 0.5:
            gB, gT = gT, gB
        gaps = (gL, gR, gB, gT)
        W = {'R': ((1, 0), gR), 'T': ((0, 1), gT), 'L': ((-1, 0), gL), 'B': ((0, -1), gB)}
        pieces = [Z_poly(T)]
        for key, (n, g) in W.items():
            pieces.append(W_poly(T, g, n))
        for (e, f) in (('R', 'T'), ('T', 'L'), ('L', 'B'), ('B', 'R')):
            pieces.append(C_poly(T, W[e][1], W[e][0], W[f][1], W[f][0]))
        pieces = [P for P in pieces if P and len(P) >= 3 and area2(P) > 0]
        for P in pieces:
            for m in near_pts(P):
                tot_s += 1
                if 'xy' not in certified(T, gaps, m, types=['xy']):
                    ok = False
                    print('  X3 FAIL soundness', (str(C), str(S)), [str(g) for g in gaps], m)
        rest = [T.verts()]
        for P in pieces:
            rest = subtract(rest, hull(P))
        for R in rest:
            for m in near_pts(R, (F(1, 10 ** 6), F(1, 10 ** 3))):
                tot_c += 1
                if 'xy' in certified(T, gaps, m, types=['xy']):
                    ok = False
                    print('  X3 FAIL completeness', (str(C), str(S)), [str(g) for g in gaps], m)
    print('X3 Thm 5 targeted: %d soundness points, %d completeness points: %s' % (tot_s, tot_c, 'PASS' if ok else 'FAIL'))
    return ok


def X4(rnd, n_pts):
    ok = True
    tot = 0
    for t in (E1B, E1C, F(1, 16), F(3, 8)):
        for (C, S) in reps(*tilt_t(t)):
            T = Tilt(C, S)
            L = F(3)
            tg = L - T.w
            s = T.s
            # (gaps, signs of the sigma / delta window centres relative to c)
            variants = [((tg, F(0), tg / 2, tg / 2), [(1, 1)]), ((tg / 2, tg / 2, tg, F(0)), [(1, -1)]),
                        ((F(0), tg, tg / 2, tg / 2), [(-1, -1)]), ((tg / 2, tg / 2, F(0), tg), [(-1, 1)]),
                        ((tg, F(0), tg, F(0)), [(1, 1), (1, -1)]), ((F(0), tg, F(0), tg), [(-1, -1), (-1, 1)])]
            for (gaps, sgns) in variants:
                c_abs = (gaps[0] + T.w / 2, gaps[2] + T.w / 2)
                for (a, b) in sgns:
                    lines = [('s', dot(c_abs, DIR['s']) + a * s, s), ('d', dot(c_abs, DIR['d']) + b * s, s)]
                    pts = [rand_point_in_Q(T, rnd, 1000) for _ in range(n_pts)]
                    pts += [(v[0] * F(999999, 10 ** 6), v[1] * F(999999, 10 ** 6)) for v in T.verts()]
                    for m in pts:
                        if not T.inQ(m):
                            continue
                        p = (c_abs[0] + m[0], c_abs[1] + m[1])
                        tot += 1
                        r, H = rule_valid_and_certifies(T, L, c_abs, lines, p)
                        if not r:
                            ok = False
                            print('  X4 FAIL', (str(C), str(S)), gaps, (a, b), m, H)
                        elif set(H) != {c_abs}:
                            ok = False
                            print('  X4 FAIL hypothesis polygon in Cont is not {c}', H)
    print('X4 Thm 6(a) explicit diagonal rules, all walls and two corners, from the definition: %d points: %s' % (
        tot, 'PASS' if ok else 'FAIL'))
    return ok


def X5(rnd):
    ok = True
    tot = 0
    for (t, gl) in ((E1B, (F(7, 10), F(4, 5), F(9, 10), F(1), F(11, 10), F(23, 20))), (E1C, (F(21, 20),))):
        for (C, S) in reps(*tilt_t(t)):
            T = Tilt(C, S)
            reg, rho = tips(T)
            L = F(10)
            tg = L - T.w
            n = (1, 0)
            others = [R for R in reg if min(dot(v, n) for v in R) <= F(1, 4)]
            for g in gl:
                gaps = (tg - g, g, tg / 2, tg / 2)
                for R in others:
                    pts = near_pts(R, (F(1, 10 ** 6), F(1, 100), F(1, 3)))
                    for _ in range(3 if QUICK else 10):
                        wts = [F(rnd.randrange(1, 1000)) for _ in R]
                        sw = sum(wts)
                        pts.append((sum(wt * v[0] for wt, v in zip(wts, R)) / sw, sum(wt * v[1] for wt, v in zip(wts, R)) / sw))
                    for m in pts:
                        tot += 1
                        got = certified(T, gaps, m)
                        if got:
                            ok = False
                            print('  X5: non-facing tip point certified', (str(C), str(S)), str(g), m, got)
    print('X5 Prop 8 remark: non-facing tip points uncertified at the tabulated gaps: %d points: %s' % (
        tot, 'PASS' if ok else 'FAIL'))
    return ok


def X6(rnd):
    res = []
    for t in (E1B, E1C):
        for (C, S) in reps(*tilt_t(t))[:4]:
            T = Tilt(C, S)
            reg, rho = tips(T)
            L = F(10)
            tg = L - T.w
            facing = [R for R in reg if min(dot(v, (1, 0)) for v in R) > F(1, 4)]
            for (g, lab) in ((T.w * F(99, 100), '0.99w'), (T.w, 'w')):
                gaps = (tg - g, g, tg / 2, tg / 2)
                hit = 0
                for R in facing:
                    for m in near_pts(R, (F(1, 10 ** 6), F(1, 100), F(1, 10), F(1, 3))):
                        if certified(T, gaps, m, types=['xs', 'xd', 'ys', 'yd']):
                            hit += 1
                res.append((lab, hit))
    at_w = sum(h for (lab, h) in res if lab == 'w')
    below = [h for (lab, h) in res if lab == '0.99w']
    print('X6 oblique pairs at right gap 0.99w: facing-tip points certified per tilt rep %s; at gap w: %d (must be 0)' % (
        below, at_w))
    return at_w == 0


def main():
    rnd = random.Random(23)
    t0 = time.time()
    r = []
    r.append(X1(rnd, 12 if QUICK else 60, 6 if QUICK else 12))
    print('  [%.0fs]' % (time.time() - t0), flush=True)
    r.append(X2())
    print('  [%.0fs]' % (time.time() - t0), flush=True)
    r.append(X3(rnd, 10 if QUICK else 40))
    print('  [%.0fs]' % (time.time() - t0), flush=True)
    r.append(X4(rnd, 4 if QUICK else 12))
    print('  [%.0fs]' % (time.time() - t0), flush=True)
    r.append(X5(rnd))
    print('  [%.0fs]' % (time.time() - t0), flush=True)
    r.append(X6(rnd))
    print('ADV EXTRA VERDICT:', 'ALL PASS' if all(r) else 'FAILURES')


if __name__ == '__main__':
    main()
