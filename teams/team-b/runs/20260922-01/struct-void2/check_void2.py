"""Exact checker for VOID2.tex (TEAM-B-R01-VOID2, worker struct-void2).

Replay (from the repository root):
    python teams/team-b/runs/20260922-01/struct-void2/check_void2.py
Expected last line: VERDICT: PASS   (runtime about 20 s)

All decisions use fractions.Fraction (exact).  Floats appear only in printed summaries.
Numbering as in VOID2.tex: L1 inner corner, L2 window, T3 inner-corner void, L4 sealed pocket (SP),
C5 interface pocket (TW), C6 vertex-edge contact (CT), T7 void budget II (charging), C8 excluded domain.
C1  exact algebra of Lemma 2 (window), kappa, and the sharpness configurations of Remark 1
C2  seeded exact SWEEP tests of Lemma 1 / Theorem 3 (inner corner): all translates along n -- tests, not proofs
C3  seeded randomized exact TESTS of Lemma 4 (sealed pocket) for contact pockets -- tests, not proofs
C4  Theorem 7 (charging) on E1V: every piece certified <= its exact actual void
C5  the same on E1R (lp-branch/e1_rational_at_V.json)
C6  algebra and sharpness of Corollaries 5 (TW) and 6 (CT), explicit bound of CT on a grid
C7  thresholds of Corollary 8 and the negative control (E1V, E1R), incl. qualifying contacts
"""
import math
import os
import random
import sys
import time
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sv2_kernel import (V, pyth, load_e1v, load_e1r, verts, SC, tan_tilt, area, clip, inter_area,
                        halfplane_clip, inside_convex, interiors_disjoint, admissible, minus_union_area,
                        piece_cover, trapezoid, mw_bound, corner_triangles, shrunk, beta_bound,
                        uniqueness_ok, ccw, cross, to_bottom)
from sv2_regions import corner_setup, ic_region, ic_min_tilt, tw_pocket, ic_region_window, local_orientation

FAIL = []


def check(cond, msg):
    if not cond:
        FAIL.append(msg)
        print('   FAIL:', msg)
    return cond


def fl(x, d=5):
    return f'{float(x):.{d}f}'


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def sq_from_mm(c, s, m, mp):
    """square {m <= n.u <= m+1, mp <= nperp.u <= mp+1}, n = (c, s), nperp = (-s, c)."""
    t, tp = m + F(1, 2), mp + F(1, 2)
    return dict(cx=t * c - tp * s, cy=t * s + tp * c, c=c, s=s)


def seg_clip_len2(A, B, poly):
    """squared length of segment [A,B] intersected with the closed convex polygon poly (exact)."""
    C = ccw(poly)
    d = (B[0] - A[0], B[1] - A[1])
    t0, t1 = F(0), F(1)
    for k in range(len(C)):
        P, Q = C[k], C[(k + 1) % len(C)]
        fA = cross(P, Q, A)
        fd = (Q[0] - P[0]) * d[1] - (Q[1] - P[1]) * d[0]
        if fd == 0:
            if fA < 0:
                return F(0)
        elif fd > 0:
            t0 = max(t0, -fA / fd)
        else:
            t1 = min(t1, -fA / fd)
    if t1 <= t0:
        return F(0)
    return (t1 - t0) ** 2 * (d[0] ** 2 + d[1] ** 2)


def in_container(P, L):
    return all(0 <= x <= L and 0 <= y <= L for (x, y) in P)


# ============================================================================ C1
def C1():
    print('C1  window lemma, kappa, sharpness of the inner-corner region')
    S, C = F(3, 5), F(4, 5)
    P = S * C / (S + C)
    K0 = [(F(0), F(0)), (S, F(0)), (P, P), (F(0), S)]
    check(area(K0) == S * S * C / (S + C) == F(36, 175), 'area K0(t0) = 36/175')
    # (P,P) lies on both ladders
    check(P / S + P / C == 1 and P / C + P / S == 1, 'vertex (P,P) on both ladders')
    eps = F(1, 64)
    Ke = halfplane_clip(halfplane_clip(K0, F(-1), F(0), -eps), F(0), F(-1), -eps)
    kappa = area(Ke)
    check(kappa == F(36, 175) - F(6, 5) * eps + F(7, 4) * eps * eps == F(537289, 2867200), 'kappa')
    strip = area(halfplane_clip(K0, F(1), F(0), eps))
    check(strip == S * eps - S * eps * eps / (2 * C) == F(3, 5) * eps - F(3, 8) * eps * eps, 'strip area')
    # ladder squares X_phi: lower-left edge from (0, cos phi) to (sin phi, 0)
    R1 = rect(F(-1), F(0), F(0), F(1))
    R2 = rect(F(0), F(1), F(-1), F(0))
    box = rect(F(0), S, F(0), S)
    Xs = []
    for (c, s) in ((C, S), (S, C)):
        X = verts(sq_from_mm(c, s, s * c, c * c - 1))
        check((F(0), c) in X and (s, F(0)) in X, 'ladder square has the ladder as lower-left edge')
        check(interiors_disjoint(X, R1) and interiors_disjoint(X, R2), 'ladder square admissible')
        tri = halfplane_clip(box, c, s, s * c)          # box cap Tri(phi)
        check(inter_area(X, box) == area(box) - area(tri), 'ladder square covers box minus Tri(phi)')
        check(inter_area(X, K0) == 0, 'ladder square misses K0')
        Xs.append(X)
    both = inter_area(clip(Xs[0], Xs[1]), box)
    unc = area(box) - inter_area(Xs[0], box) - inter_area(Xs[1], box) + both
    check(unc == area(K0), 'intersection of the two ladder voids in the box equals K0 exactly')
    # the two ladder squares overlap (they are two different configurations, not one packing)
    check(not interiors_disjoint(Xs[0], Xs[1]), 'the two ladder squares overlap')
    # one ladder square alone leaves |Tri(t0)| = sin(2 t0)/4 > |K0|
    check(S * C / 2 == F(6, 25) and F(6, 25) > F(36, 175), 'single ladder void 6/25 > 36/175')
    # single orientation phi (signed window [phi, phi]): the ladder square leaves exactly Tri(phi) void in
    # the box (0, sin phi) x (0, cos phi): the constant sin(2 phi)/4 of Theorem 3 is attained
    for (c, s) in ((C, S), (S, C), (F(12, 13), F(5, 13))):
        X = verts(sq_from_mm(c, s, s * c, c * c - 1))
        bx = rect(F(0), s, F(0), c)
        check(interiors_disjoint(X, R1) and interiors_disjoint(X, R2), 'ladder admissible')
        check(area(bx) - inter_area(X, bx) == s * c / 2, 'single orientation: void of the box = sin cos / 2')
    ks = F(1, 2) * S * C * (1 - eps * (1 / S + 1 / C)) ** 2
    Tt = halfplane_clip(halfplane_clip(halfplane_clip(rect(F(0), F(1), F(0), F(1)), C, S, S * C), F(-1), F(0), -eps),
                        F(0), F(-1), -eps)
    check(area(Tt) == ks == F(1611867, 7372800), 'kappa_s = |Tri(t0) cap {x,y > eps}|')
    print('    single-orientation corner: kappa_s =', ks, '=', fl(ks, 6), '(minimum over phi in [t0, pi/2-t0])')
    print('    |K0| = 36/175 =', fl(F(36, 175), 6), ' kappa =', kappa, '=', fl(kappa, 6),
          ' uncovered box area under both ladders =', fl(unc, 6))
    return kappa


# ============================================================================ C2
def overlap_interval(P0, n, R):
    """open interval of m such that the interiors of P0 + m n and R intersect (SAT over the edge normals
    of both convex polygons); None if empty.  Exact."""
    lo, hi = None, None
    for nu in edge_normals_all(P0, R):
        k = n[0] * nu[0] + n[1] * nu[1]
        a0 = min(nu[0] * x + nu[1] * y for (x, y) in P0)
        a1 = max(nu[0] * x + nu[1] * y for (x, y) in P0)
        b0 = min(nu[0] * x + nu[1] * y for (x, y) in R)
        b1 = max(nu[0] * x + nu[1] * y for (x, y) in R)
        if k == 0:
            if not (a0 < b1 and a1 > b0):
                return None
            continue
        u, w = (b0 - a1) / k, (b1 - a0) / k
        if k < 0:
            u, w = w, u
        lo = u if lo is None else max(lo, u)
        hi = w if hi is None else min(hi, w)
    if lo is None:
        return (None, None)
    return (lo, hi) if lo < hi else None


def edge_normals_all(P, Q):
    out = []
    for T in (P, Q):
        for k in range(len(T)):
            A, B = T[k], T[(k + 1) % len(T)]
            out.append((B[1] - A[1], A[0] - B[0]))
    return out


def feasible_inf(Bi, bad):
    """infimum of the set  Bi minus (union of the open intervals in bad)  (Bi an open interval); None if empty."""
    def inside(x, I):
        return I is not None and I[0] < x < I[1]
    pts = sorted(set([Bi[0], Bi[1]] + [e for I in bad if I is not None for e in I if Bi[0] < e < Bi[1]]))
    for j in range(len(pts) - 1):
        u, w = pts[j], pts[j + 1]
        if j > 0 and not any(inside(u, I) for I in bad):
            return u                                     # an isolated feasible break point
        mid = (u + w) / 2
        if not any(inside(mid, I) for I in bad):
            return u
    return None


def C2(n_iter=4000, seed=20260922):
    """For random windows, slits, rectangles, orientations phi in the window and offsets m', compute EXACTLY
    the set of all m for which the square {m <= n.u <= m+1, m' <= nperp.u <= m'+1} is interior-disjoint
    from R1 and R2 and meets the open box (alpha,q)x(beta,p), and assert that its infimum is >= sin cos."""
    print('C2  exact sweep tests of Lemma 1 (all translates along n; tests, not proofs)')
    rng = random.Random(seed)
    stats = dict(cases=0, feasible=0, tight=0, equal=0, viol=0, window_pts=0)
    for it in range(n_iter):
        r1 = F(rng.randint(3, 80), 100)
        r2 = F(rng.randint(int(r1 * 100), 97), 100)
        c1, s1 = pyth(r1)
        c2, s2 = pyth(r2)
        p = c1 + F(rng.randint(0, 30), 100) * rng.randint(0, 1)
        q = s2 + F(rng.randint(0, 30), 100) * rng.randint(0, 1)
        alpha = min(s1, F(rng.randint(0, 20), 100)) if rng.random() < 0.6 else F(0)
        beta = min(c2, F(rng.randint(0, 20), 100)) if rng.random() < 0.6 else F(0)
        if alpha + beta >= 1:
            continue
        w1 = beta * s2 / c2 + F(rng.randint(0, 50), 100) + F(1, 1000)
        w2 = alpha * c1 / s1 + F(rng.randint(0, 50), 100) + F(1, 1000)
        R1 = rect(-w1, F(0), beta, p)
        R2 = rect(alpha, q, -w2, F(0))
        box = rect(alpha, q, beta, p)
        r = r1 + (r2 - r1) * F(rng.randint(0, 100), 100)
        c, s = pyth(r)
        mp = -s * s + F(rng.randint(-400, 400), 1000) if rng.random() < 0.6 else F(rng.randint(-1300, 600), 1000)
        X0 = verts(sq_from_mm(c, s, F(0), mp))
        n = (c, s)
        stats['cases'] += 1
        Bi = overlap_interval(X0, n, box)
        if Bi is None or Bi == (None, None):
            continue
        inf = feasible_inf(Bi, [overlap_interval(X0, n, R1), overlap_interval(X0, n, R2)])
        if inf is None:
            continue
        stats['feasible'] += 1
        if inf < s * c:
            stats['viol'] += 1
        elif inf == s * c:
            stats['equal'] += 1
        elif inf - s * c < F(1, 100):
            stats['tight'] += 1
        # window lemma: points of Tri(phi1) cap Tri(phi2) lie in Tri(phi)
        z = (s1 * F(rng.randint(1, 99), 100), c2 * F(rng.randint(1, 99), 100))
        if z[0] * c1 + z[1] * s1 < s1 * c1 and z[0] * c2 + z[1] * s2 < s2 * c2:
            stats['window_pts'] += 1
            if not (z[0] * c + z[1] * s < s * c):
                stats['viol'] += 1
    check(stats['viol'] == 0, 'Lemma 1 violated in an exact sweep test')
    check(stats['feasible'] >= 1000 and stats['equal'] + stats['tight'] >= 100, 'too few meaningful IC tests')
    print('    ', stats)


# ============================================================================ C3
def C3(n_iter=2500, seed=917):
    print('C3  randomized exact tests of Lemma 4 on contact pockets (tests, not proofs)')
    rng = random.Random(seed)
    stats = dict(configs=0, intruders=0, entering=0, near_equal=0, viol=0)
    for it in range(n_iter):
        cd, sd = pyth(F(rng.randint(2, 98), 100))
        a = F(rng.randint(5, 100), 100)
        b = F(rng.randint(5, 100), 100)
        g = F(rng.randint(0, 12), 100) if rng.random() < 0.6 else F(0)
        x0 = (a - 1) * F(rng.randint(0, 100), 100)
        X = rect(x0, x0 + 1, F(-1), F(0))
        v = (F(0), g)
        f = (cd, sd)
        fp = (-sd, cd)
        Y = [v, (v[0] + f[0], v[1] + f[1]), (v[0] + f[0] + fp[0], v[1] + f[1] + fp[1]), (v[0] + fp[0], v[1] + fp[1])]
        p1 = (a, F(0))
        p2 = (b * cd, g + b * sd)
        Pi = [(F(0), F(0)), p1, p2, v] if g > 0 else [(F(0), F(0)), p1, p2]
        M2 = (p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2
        if not (M2 < 1 and g < 1 and area(Pi) + (M2 + g * g) / 4 < 1):
            continue
        if not (interiors_disjoint(X, Y) and inter_area(X, Pi) == 0 and inter_area(Y, Pi) == 0):
            FAIL.append('C3 setup')
            continue
        stats['configs'] += 1
        for rep in range(4):
            if rng.random() < 0.5:
                # perturbation of the extremal intruder of Corollary 6
                k = (a * cd * cd, a * cd * sd)
                cz, sz = pyth(F(rng.randint(-40, 40), 1000))
                e1 = (cd * cz - sd * sz, sd * cz + cd * sz)          # f rotated by the perturbation
                e2 = (e1[1], -e1[0])
                sh = (F(rng.randint(-60, 60), 1000), F(rng.randint(-60, 60), 1000))
                base = (k[0] + sh[0], k[1] + sh[1])
                Z = [base, (base[0] + e1[0], base[1] + e1[1]), (base[0] + e1[0] + e2[0], base[1] + e1[1] + e2[1]),
                     (base[0] + e2[0], base[1] + e2[1])]
            else:
                cz, sz = pyth(F(rng.randint(-99, 99), 100))
                ctr = (F(rng.randint(-60, 160), 100), F(rng.randint(-40, 140), 100))
                Z = verts(dict(cx=ctr[0], cy=ctr[1], c=cz, s=sz))
            if not (interiors_disjoint(Z, X) and interiors_disjoint(Z, Y)):
                continue
            stats['intruders'] += 1
            A = inter_area(Z, Pi)
            bound = (seg_clip_len2(p1, p2, Z) + (seg_clip_len2(v, (F(0), F(0)), Z) if g > 0 else 0)) / 4
            if A > 0:
                stats['entering'] += 1
                if A >= bound * F(9, 10):
                    stats['near_equal'] += 1
            if A > bound:
                stats['viol'] += 1
    check(stats['viol'] == 0, 'Lemma 4 cap inequality violated')
    check(stats['entering'] >= 100 and stats['near_equal'] >= 10, 'too few meaningful SP tests')
    print('    ', stats)


# ============================================================================ C4 / C5
HW = {'bottom': F(7, 10), 'top': F(6686, 10000), 'left': F(3, 4), 'right': F(6686, 10000)}
TAU = F(1, 64)
CORNERS = [(6, 9, 1, 1), (16, 12, -1, 1)]
# (iY, kY, iX, eX, toward, a_frac, b): wedge pockets chosen by discovery/explore_greedy.py (exploratory);
# any choice is valid, the hypotheses are re-verified exactly here.
POCKETS = [(15, 1, 3, 2, -1, F(1), F(1)), (3, 2, 7, 0, 1, F(1), F(13, 16)), (5, 0, 16, 2, 1, F(1), F(1, 2)),
           (15, 1, 3, 2, 1, F(1), F(1, 8)), (10, 0, 7, 1, -1, F(1), F(11, 16))]


def account(sq, label):
    L = V
    check(admissible(sq, L), f'{label} admissible (exact)')
    rows, earlier, tri_meta = [], [], []
    for w in ('bottom', 'top', 'left', 'right'):
        T = trapezoid(w, L, HW[w])
        b = mw_bound(sq, w, L, HW[w])
        act = area(T) - sum(inter_area(verts(q), T) for q in sq)
        rows.append(('wall', w, b, act, area(T)))
        earlier.append(T)
    for q in sq:
        if tan_tilt(q) <= TAU:
            continue
        check(uniqueness_ok(q, TAU), 'cos t + 4 sin tau < 1')
        beta = beta_bound(q, TAU)
        for nm, (O, A, B) in sorted(corner_triangles(q).items()):
            D = shrunk(O, A, B, TAU)
            others = [o for o in sq if o is not q and inter_area(verts(o), D) > 0]
            if not all(tan_tilt(o) <= TAU for o in others):
                continue
            check(inter_area(verts(q), D) == 0 and in_container(D, L), 'owner misses its triangle; inside')
            ck = F(0) if not others else beta
            Pk, _ = minus_union_area(D, earlier)
            cov = piece_cover(D, earlier, sq)
            cert = Pk - min(ck, Pk)
            rows.append(('tri', f"{q['i']}{nm}{'(untouched)' if not others else ''}", cert, Pk - cov, Pk))
            tri_meta.append((q, nm, bool(others)))
            earlier.append(D)
    for (i1, i2, sx, sy) in CORNERS:
        cs = corner_setup(sq, i1, i2, sx, sy)
        Bx, meet, tmin = ic_min_tilt(sq, cs)
        q3 = [q for q in meet if tan_tilt(q) == tmin][0]
        S, C = SC(q3)
        Ksym, aKsym, _ = ic_region(cs, S, C)                 # unsigned window [t0, pi/2 - t0]
        K, aK, win, meet2 = ic_region_window(sq, cs)       # signed window of the actual orientations
        check(all(inside_convex(z, Bx) for z in K) and in_container(K, L), 'K inside its box and container')
        check(all(inter_area(verts(q), K) == 0 for q in sq), 'K is void on this packing')
        check(inter_area(Ksym, K) == aKsym, 'unsigned-window region inside the signed-window region')
        Pk, _ = minus_union_area(K, earlier)
        cov = piece_cover(K, earlier, sq)
        wdeg = [round(math.degrees(math.atan2(float(w[1]), float(w[0]))), 3) for w in win]
        rows.append(('corner', f'{i1}/{i2} window {wdeg} deg, meet {[q["i"] for q in meet]}, |K|={fl(aK)}'
                     f' (unsigned {fl(aKsym)})', Pk, Pk - cov, Pk))
        earlier.append(K)
    for args in POCKETS:
        W = tw_pocket(sq, *args)
        Pp = W['poly']
        check(in_container(Pp, L), 'pocket inside the container')
        Pk, _ = minus_union_area(Pp, earlier)
        cov = piece_cover(Pp, earlier, sq)
        cert = Pk - min(W['cov'], Pk)
        dl = math.degrees(math.acos(float(W['cosd'])))
        rows.append(('pocket', f"{W['name']} delta={dl:.2f} |Pi|={fl(W['area'])} c={fl(W['cov'])}",
                     cert, Pk - cov, Pk))
        earlier.append(Pp)
    void = V * V - 17
    tot_c = sum(r[2] for r in rows)
    tot_a = sum(r[3] for r in rows)
    for r in rows:
        check(r[2] <= r[3], f'{label}: certified <= actual for {r[0]} {r[1]}')
    groups = {}
    for r in rows:
        g = groups.setdefault(r[0], [F(0), F(0), 0])
        g[0] += r[2]
        g[1] += r[3]
        g[2] += 1
    print(f'    {label}: region (charged in order)           certified   actual void')
    for r in rows:
        if r[0] in ('corner', 'pocket'):
            print(f'      {r[0]:6s} {r[1]:58s} {fl(r[2])}  {fl(r[3])}')
    for k in ('wall', 'tri', 'corner', 'pocket'):
        print(f'      group {k:6s} (n={groups[k][2]:2d}): certified {fl(groups[k][0])}  actual {fl(groups[k][1])}'
              f'  slack {fl(groups[k][1] - groups[k][0])}')
    print(f'      total certified {fl(tot_c)} of void {fl(void)} = {float(tot_c / void) * 100:.2f}%;'
          f' void in no region {fl(void - tot_a)}')
    check(tot_c <= tot_a <= void, f'{label}: certified <= actual <= total void')
    return dict(rows=rows, groups=groups, total=tot_c, actual=tot_a, void=void, tri_meta=tri_meta)


# ============================================================================ C6
def C6():
    print('C6  Corollaries 5 (TW) and 6 (CT): algebra and sharpness')
    cd, sd = F(4, 5), F(3, 5)
    a = F(1, 2)
    b = a * (sd + cd)
    X = rect(a - 1, a, F(-1), F(0))
    f, fp = (cd, sd), (-sd, cd)
    Y = [(F(0), F(0)), f, (f[0] + fp[0], f[1] + fp[1]), fp]
    k = (a * cd * cd, a * cd * sd)
    e2 = (sd, -cd)
    Z = [k, (k[0] + f[0], k[1] + f[1]), (k[0] + f[0] + e2[0], k[1] + f[1] + e2[1]), (k[0] + e2[0], k[1] + e2[1])]
    check(interiors_disjoint(X, Y) and interiors_disjoint(X, Z) and interiors_disjoint(Y, Z), 'sharp config admissible')
    p1, p2 = (a, F(0)), (b * cd, b * sd)
    Pi = [(F(0), F(0)), p1, p2]
    M2 = (p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2
    void = area(Pi) - inter_area(Z, Pi) - inter_area(X, Pi) - inter_area(Y, Pi)
    check(void == area(Pi) - M2 / 4 == a * a * 2 * sd * cd / 4 == F(3, 50), 'sharp: void = a^2 sin(2 delta)/4')
    print('    delta = atan(3/4), a = 1/2, b = 7/10: void(Pi) = bound =', void)
    # algebraic identities at random rationals (Pythagorean delta)
    rng = random.Random(5)
    for _ in range(200):
        cd, sd = pyth(F(rng.randint(1, 99), 100))
        a, b, g = F(rng.randint(1, 100), 100), F(rng.randint(1, 100), 100), F(rng.randint(0, 30), 100)
        p1, p2, v = (a, F(0)), (b * cd, g + b * sd), (F(0), g)
        Pi = [(F(0), F(0)), p1, p2, v]
        M2 = (p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2
        Fv = a * b * (sd + cd) / 2 - (a * a + b * b) / 4
        check(area(Pi) == (a * b * sd + a * g + b * g * cd) / 2, 'area of Pi')
        check(area(Pi) - (M2 + g * g) / 4 == Fv + g / 2 * (a + b * (cd - sd)) - g * g / 2, 'identity of Cor. 6')
        bs = a * (sd + cd)
        Fs = a * bs * (sd + cd) / 2 - (a * a + bs * bs) / 4
        check(Fs == a * a * 2 * sd * cd / 4 and Fv == Fs - (b - bs) ** 2 / 4, 'max over b')
        check(a * b * (cd + sd) / 2 - (a * a + b * b) / 4 == a * b * (sd + cd) / 2 - (a * a + b * b) / 4, 'symm')
    # Corollary CT (vertex-edge contact): sharp midpoint configuration X, Y, Z+, Z-
    cd, sd = F(4, 5), F(3, 5)
    a = F(1, 2)
    X = rect(F(-1, 2), F(1, 2), F(-1), F(0))
    f, fp = (cd, sd), (-sd, cd)
    Y = [(F(0), F(0)), f, (f[0] + fp[0], f[1] + fp[1]), fp]
    kp = (a * cd * f[0], a * cd * f[1])                  # Z+ : k+ + [0,1] f + [0,1] (-fp)
    Zp = [kp, (kp[0] + f[0], kp[1] + f[1]), (kp[0] + f[0] - fp[0], kp[1] + f[1] - fp[1]), (kp[0] - fp[0], kp[1] - fp[1])]
    km = (a * sd * fp[0], a * sd * fp[1])                # Z- : k- + [0,1] fp + [0,1] (-f)
    Zm = [km, (km[0] + fp[0], km[1] + fp[1]), (km[0] + fp[0] - f[0], km[1] + fp[1] - f[1]), (km[0] - f[0], km[1] - f[1])]
    sqs = [X, Y, Zp, Zm]
    check(all(interiors_disjoint(sqs[i], sqs[j]) for i in range(4) for j in range(i + 1, 4)), 'CT sharp config admissible')
    bp, bm = a * (sd + cd), a * (cd + sd)
    Pp = [(F(0), F(0)), (a, F(0)), (bp * f[0], bp * f[1])]
    Pm = [(F(0), F(0)), (bm * fp[0], bm * fp[1]), (-a, F(0))]
    vo = area(Pp) + area(Pm) - sum(inter_area(Z, Pp) + inter_area(Z, Pm) for Z in sqs)
    check(vo == F(1, 8) * 2 * sd * cd == F(3, 25), 'CT: void of the two pockets = sin(2 delta)/8 = 3/25')
    print('    Cor. CT midpoint contact, tan delta = 3/4: void(Pi+ u Pi-) =', vo, '= sin(2 delta)/8 (attained)')
    # explicit bound of Cor. CT: hypotheses of Cor. TW and the value, on a grid of rational delta, a+, g
    nt = 0
    for rr in range(1, 100, 3):
        cd, sd = pyth(F(rr, 100))
        for ap in [F(k, 20) for k in range(0, 21)]:
            for g in (F(0), F(1, 1000), F(1, 100)):
                tot = F(0)
                for (a0, s_, c_) in ((ap, sd, cd), (1 - ap, cd, sd)):
                    ab = min(a0, F(7, 10))
                    if ab == 0:
                        continue
                    bb = ab * (s_ + c_)
                    M2 = ab * ab + bb * bb - 2 * ab * bb * c_ + 2 * g * bb * s_ + g * g
                    Par = (ab * bb * s_ + ab * g + bb * g * c_) / 2
                    check(bb < 1 and M2 < 1 and Par + (M2 + g * g) / 4 < 1, 'CT: hypotheses of Cor. TW')
                    tot += Par - (M2 + g * g) / 4
                    nt += 1
                check(tot >= F(49, 400) * 2 * sd * cd - g, 'CT: explicit bound 49/400 sin 2delta - g')
                if F(3, 10) <= ap <= F(7, 10):
                    check(tot >= F(1, 8) * 2 * sd * cd - g, 'CT: bound sin(2delta)/8 - g in the middle range')
    print(f'    Cor. CT explicit bound verified exactly on {nt} pocket instances (grid of delta, a+, g)')


# ============================================================================ C7
def psi(L, h):
    return L * L * h / (2 * (L + 2 * h))


TABLE_C = [0, 1, 2, 4, 6, 8, 10]


def contacts(sq):
    """qualifying vertex-edge contacts of Corollary CT: vertex v of Y at distance 0 <= g <= 1/1000 beyond
    edge e of X, foot in e, both edges of Y at v leaving the line of e away from X, sin(2 delta) >= 24/25.
    Returns (iY, kY, iX, eX, g, value) with value = sin(2delta)/4 (abar+^2 + abar-^2) - g."""
    out = []
    for Y in sq:
        PY = verts(Y)
        for X in sq:
            if X is Y:
                continue
            PX = verts(X)
            for e in range(4):
                A, B = PX[e], PX[(e + 1) % 4]
                d = (B[0] - A[0], B[1] - A[1])
                nout = (d[1], -d[0])
                for k in range(4):
                    v = PY[k]
                    w = (v[0] - A[0], v[1] - A[1])
                    g = w[0] * nout[0] + w[1] * nout[1]
                    t = w[0] * d[0] + w[1] * d[1]
                    if not (0 <= g <= F(1, 1000) and 0 <= t <= 1):
                        continue
                    fs = [(PY[(k + 1) % 4][0] - v[0], PY[(k + 1) % 4][1] - v[1]),
                          (PY[(k - 1) % 4][0] - v[0], PY[(k - 1) % 4][1] - v[1])]
                    if not all(f[0] * nout[0] + f[1] * nout[1] > 0 for f in fs):
                        continue
                    fplus = max(fs, key=lambda f: f[0] * d[0] + f[1] * d[1])
                    cdel = fplus[0] * d[0] + fplus[1] * d[1]
                    sdel = fplus[0] * nout[0] + fplus[1] * nout[1]
                    s2 = 2 * sdel * cdel
                    if s2 < F(24, 25):
                        continue
                    ap, am = min(1 - t, F(7, 10)), min(t, F(7, 10))
                    out.append((Y['i'], k, X['i'], e, g, s2 / 4 * (ap * ap + am * am) - g))
    return out


def C7(kappa, res_v, res_r):
    print('C7  Corollary 8 thresholds and negative control')
    hs = F(6686, 10000)
    ps = psi(V, hs)
    v0 = F(1, 4) * (F(24, 25) - F(128, 4097)) - F(1, 8)
    ve = F(1, 4) * (F(24, 25) - F(128, 4097))
    check(v0 == F(87831, 819400) and ve == F(23782, 102425), 'v0, ve as in VOIDBUDGET')
    B = V * V - 17
    table = {}
    for k in range(4):
        row = []
        for c in TABLE_C:
            m = 0
            while not (k * ps + m * v0 + c * kappa > B):
                m += 1
            row.append(m)
        table[k] = row
        print(f'    k={k}: least m1 for c in {TABLE_C}: {row}')
    # the column c = 0 must reproduce VOIDBUDGET Corollary 5
    check([table[k][0] for k in range(4)] == [46, 35, 23, 12], 'c = 0 reproduces VOIDBUDGET thresholds')
    # negative control on E1V and E1R
    t0t = F(3, 4)
    for label, sq, res in (('E1V', load_e1v(), res_v), ('E1R', load_e1r(), res_r)):
        L = V
        kk = 0
        for w in ('bottom', 'top', 'left', 'right'):
            near = []
            for q in sq:
                P = [to_bottom(p, w, L) for p in verts(q)]
                if min(p[1] for p in P) < hs:
                    near.append(q)
            # all-apex at h*: sin t >= h* for every square within distance < h*
            if all(SC(q)[0] >= hs for q in near):
                kk += 1
        m1 = sum(1 for (q, nm, touched) in res['tri_meta'] if tan_tilt(q) >= t0t and touched)
        m2 = sum(1 for (q, nm, touched) in res['tri_meta'] if tan_tilt(q) >= t0t and not touched)
        cc, cval_corner = 0, F(0)
        kappa_s = F(1611867, 7372800)
        for (i1, i2, sx, sy) in CORNERS:
            cs = corner_setup(sq, i1, i2, sx, sy)
            ok = cs['p'] >= F(4, 5) and cs['q'] >= F(4, 5) and cs['w1'] >= F(1, 2) and cs['w2'] >= F(1, 2)
            ok = ok and cs['alpha_s'] <= F(1, 64) and cs['beta_s'] <= F(1, 64)
            e = F(1, 64)
            pts = [cs['glob']((e, e)), cs['glob']((F(4, 5), F(4, 5)))]
            bx = rect(min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts))
            meet = [q for q in sq if inter_area(verts(q), bx) > 0]
            ok = ok and all(tan_tilt(q) >= t0t for q in meet)
            K0 = [(F(0), F(0)), (F(3, 5), F(0)), (F(12, 35), F(12, 35)), (F(0), F(3, 5))]
            Kp = halfplane_clip(halfplane_clip(K0, F(-1), F(0), -e), F(0), F(-1), -e)
            ok = ok and in_container([cs['glob'](z) for z in Kp], L) and area(Kp) == kappa
            same = ok and len(set(local_orientation(q, cs) for q in meet)) == 1
            if same:
                c1, s1 = local_orientation(meet[0], cs)
                Ts = halfplane_clip(halfplane_clip(halfplane_clip(rect(F(0), F(1), F(0), F(1)), c1, s1, s1 * c1),
                                                   F(-1), F(0), -e), F(0), F(-1), -e)
                same = in_container([cs['glob'](z) for z in Ts], L) and area(Ts) >= kappa_s
            if ok:
                cc += 1
                cval_corner += kappa_s if same else kappa
            print(f'    {label} corner {i1}/{i2}: clean (Cor. 8 definition) = {ok}, single orientation = {same};'
                  f' squares meeting the box:'
                  f' {[q["i"] for q in meet]}; slits {fl(cs["alpha_s"], 7)}, {fl(cs["beta_s"], 7)}')
        pockets = sum((tw_pocket(sq, *a)['area'] - tw_pocket(sq, *a)['cov']) for a in POCKETS)
        cons = contacts(sq)
        cval = sum(c[-1] for c in cons)
        check(all(c[-1] >= F(583, 5000) for c in cons), 'each qualifying contact worth >= pi_c')
        lhs = kk * ps + m1 * v0 + m2 * ve + cval_corner + cval + pockets
        print(f'    {label}: qualifying contacts (Cor. CT, gap <= 1/1000, sin 2delta >= 24/25): {len(cons)}: '
              f'{[(c[0], c[1], c[2], c[3]) for c in cons]}, total value {fl(cval)}')
        print(f'    {label}: k={kk}, m1={m1}, m2={m2}, c={cc} (corner value {fl(cval_corner)}), contacts {fl(cval)},'
              f' pockets {fl(pockets)}: '
              f'sum of ALL feature values (overlaps included) {fl(lhs)} < V^2-17 = {fl(B)}')
        check(kk == 0 and lhs < B, f'{label} negative control')
    return table


def main():
    t = time.time()
    kappa = C1()
    C2()
    C3()
    print('C4  Theorem 7 on E1V (exact)')
    rv = account(load_e1v(), 'E1V')
    print('C5  Theorem 7 on E1R (exact)')
    rr = account(load_e1r(), 'E1R')
    check(abs(rv['total'] - rr['total']) < F(1, 10 ** 4), 'E1V and E1R totals agree to 1e-4')
    C6()
    C7(kappa, rv, rr)
    print(f'time {time.time() - t:.1f} s')
    print('VERDICT:', 'PASS' if not FAIL else f'FAIL ({len(FAIL)})')


if __name__ == '__main__':
    main()
