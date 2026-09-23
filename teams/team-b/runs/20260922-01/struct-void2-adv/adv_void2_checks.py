"""Exact checks of VOID2.tex items 1-4 and 6 (own code; Fractions only).
B1  Lemma 1: exact infimum of the admissible translates m (all four separating axes, as intervals in m)
    for seeded random windows / slits / rectangles at the extremes of (a)-(d); must be >= sin cos.
    Control: with (b) violated the same tester must find violations.   (tests, not proofs)
B2  Lemma 2 / Theorem 3: |K0|, (S) area formula, sharpness configurations (ladder squares).
B3  Lemma 4: seeded random intruders into contact pockets; |Z cap Pi| <= (|M cap Z|^2+|O2 cap Z|^2)/4.
B4  Corollaries 5, 6: identities, sharp configurations (3/50, 3/25), constants on an exact grid.
B6  Corollary 8: kappa, kappa_s, pi_c, v0, ve, psi*, threshold table, monotonicity in L.
Replay: python teams/team-b/runs/20260922-01/struct-void2-adv/adv_void2_checks.py
"""
from fractions import Fraction as F
import random
from adv_kernel import (verts, square_from, inter_area, interiors_disjoint, area, clip_hp, rect, ccw, fl,
                        V, inside_convex)

FAIL = []


def check(c, msg):
    print(('    ok   ' if c else '    FAIL ') + msg)
    if not c:
        FAIL.append(msg)


def pyth(t):
    t = F(t)
    return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)      # (cos, sin) of 2 atan t


# ============================================================================ B1
def inf_m(c, s, mp, R1, R2, box):
    """exact infimum of {m : X(m,mp) interior-disjoint from R1, R2 and meeting the open box}, or None."""
    def xr(m):
        return (m * c - mp * s - s, m * c - mp * s + c)

    def disjoint_set(R):
        x0, x1, y0, y1 = R
        # axis n^perp: independent of m
        a0, a1 = -s * x1 + c * y0, -s * x0 + c * y1
        if mp + 1 <= a0 or a1 <= mp:
            return 'all'
        ups, los = [], []
        # axis n: [m, m+1] vs [c x0 + s y0, c x1 + s y1]
        ups.append(c * x0 + s * y0 - 1)
        los.append(c * x1 + s * y1)
        # axis x: [mc - mp s - s, mc - mp s + c] vs [x0, x1]
        ups.append((x0 + mp * s - c) / c)
        los.append((x1 + mp * s + s) / c)
        # axis y: [ms + mp c, ms + mp c + s + c] vs [y0, y1]
        ups.append((y0 - mp * c - s - c) / s)
        los.append((y1 - mp * c) / s)
        U, Lo = max(ups), min(los)
        if U >= Lo:
            return 'all'
        return (U, Lo)          # disjoint iff m <= U or m >= Lo
    ax0, ax1, ay0, ay1 = box
    # meets open box: strict overlaps on n^perp, n, x, y
    b0, b1 = -s * ax1 + c * ay0, -s * ax0 + c * ay1
    if not (mp < b1 and mp + 1 > b0):
        return None
    lo = max(c * ax0 + s * ay0 - 1, (ax0 + mp * s - c) / c, (ay0 - mp * c - s - c) / s)
    hi = min(c * ax1 + s * ay1, (ax1 + mp * s + s) / c, (ay1 - mp * c) / s)
    if not lo < hi:
        return None
    # feasible = (lo, hi) cap D1 cap D2 ; each D = (-inf, U] u [Lo, inf) or all
    ivs = [(lo, hi)]
    for R in (R1, R2):
        D = disjoint_set(R)
        if D == 'all':
            continue
        U, Lo = D
        new = []
        for (a, b) in ivs:
            if a < U:
                new.append((a, min(b, U)))
            if b > Lo:
                new.append((max(a, Lo), b))
        ivs = [(a, b) for (a, b) in new if a < b or (a == b)]
    ivs = [(a, b) for (a, b) in ivs if a < b]     # open-interval pieces with interior (m range open at lo)
    if not ivs:
        return None
    return min(a for a, b in ivs)


def B1(n_iter=3000, seed=20260923, violate_b=False):
    rnd = random.Random(seed)
    viol = tight = feas = 0
    worst = None
    for it in range(n_iter):
        t1 = F(rnd.randint(1, 400), 1000)
        t2 = F(rnd.randint(int(t1 * 1000), 999), 1000)
        c1, s1 = pyth(t1)       # phi1 = 2 atan t1
        c2, s2 = pyth(t2)
        if not (c1 > 0 and c2 > 0 and s1 > 0):
            continue
        tp = t1 + (t2 - t1) * F(rnd.randint(0, 100), 100)
        c, s = pyth(tp)
        mode = rnd.randint(0, 3)
        alpha = s1 if mode in (0, 2) else s1 * F(rnd.randint(0, 100), 100)
        beta = c2 if mode in (1, 2) else c2 * F(rnd.randint(0, 100), 100)
        if violate_b:
            alpha = s1 * F(rnd.randint(101, 130), 100)
        if alpha + beta >= 1:
            scale = F(rnd.randint(50, 99), 100) / (alpha + beta)
            alpha, beta = alpha * scale, beta * scale
            if violate_b:
                alpha = max(alpha, s1 * F(101, 100))
                if alpha + beta >= 1:
                    beta = (1 - alpha) * F(1, 2)
                if alpha >= 1:
                    continue
        w1 = beta * s2 / c2 * (1 if rnd.random() < .5 else F(rnd.randint(100, 300), 100))
        w2 = alpha * c1 / s1 * (1 if rnd.random() < .5 else F(rnd.randint(100, 300), 100))
        w1 = max(w1, F(1, 10**6))
        w2 = max(w2, F(1, 10**6))
        p = max(c1, beta + F(1, 1000)) * (1 if rnd.random() < .5 else F(rnd.randint(100, 150), 100))
        q = max(s2, alpha + F(1, 1000)) * (1 if rnd.random() < .5 else F(rnd.randint(100, 150), 100))
        R1 = (-w1, F(0), beta, p)
        R2 = (alpha, q, -w2, F(0))
        box = (alpha, q, beta, p)
        crit = [-alpha * s, beta * c - 1, -alpha * s - F(1, 1000), beta * c - 1 + F(1, 1000)]
        mps = crit + [F(rnd.randint(-2000, 1000), 1000) for _ in range(12)]
        for mp in mps:
            m = inf_m(c, s, mp, R1, R2, box)
            if m is None:
                continue
            feas += 1
            d = m - s * c
            if d < 0:
                viol += 1
            elif d == 0:
                tight += 1
            if worst is None or d < worst:
                worst = d
    return feas, viol, tight, worst


# ============================================================================ B2
def B2():
    S, C = F(3, 5), F(4, 5)
    P = S * C / (S + C)
    K0 = [(F(0), F(0)), (S, F(0)), (P, P), (F(0), S)]
    check(area(K0) == S * S * C / (S + C) == F(36, 175), '|K0(t0)| = S^2 C/(S+C) = 36/175')
    # K0 = Tri(t0) cap Tri(pi/2 - t0) (as polygons, from the unit square)
    Tri = lambda c, s: clip_hp(rect(F(0), F(1), F(0), F(1)), c, s, s * c)
    both = clip_hp(Tri(C, S), S, C, S * C)          # n(t0) = (C, S); n(pi/2-t0) = (S, C)
    check(area(both) == F(36, 175), 'Tri(t0) cap Tri(pi/2-t0) has area 36/175')
    # (S) area formula and bound for random rational orientations and slits
    rnd = random.Random(5)
    okS = True
    for _ in range(300):
        c, s = pyth(F(rnd.randint(1, 999), 1000))
        a, b = F(rnd.randint(0, 300), 1000), F(rnd.randint(0, 300), 1000)
        K = clip_hp(clip_hp(Tri(c, s), F(-1), F(0), -a), F(0), F(-1), -b)
        x = 1 - a / s - b / c
        form = s * c / 2 * x * x if x > 0 else F(0)
        okS = okS and area(K) == form and form >= s * c / 2 - a * c - b * s
    check(okS, '(S): |K| = (sc/2)(1 - a/s - b/c)_+^2 >= sin(2phi)/4 - a c - b s (300 exact cases)')
    # sharpness: ladder squares
    okL = True
    for t in (F(1, 3), F(1, 2), F(3, 4), F(1, 7)):
        c, s = pyth(t)
        n, npp = (c, s), (-s, c)
        m, mp = s * c, -s * s
        ctr = ((m + F(1, 2)) * n[0] + (mp + F(1, 2)) * npp[0], (m + F(1, 2)) * n[1] + (mp + F(1, 2)) * npp[1])
        X = verts(square_from(ctr, c, s))
        exp = {(F(0), c), (s, F(0)), (s + c, s), (c, c + s)}
        okL = okL and set(X) == exp
        okL = okL and interiors_disjoint(X, rect(F(-1), F(0), F(0), F(1))) and \
            interiors_disjoint(X, rect(F(0), F(1), F(-1), F(0)))
        Bp = rect(F(0), s, F(0), c)
        okL = okL and area(Bp) - inter_area(X, Bp) == s * c / 2
    check(okL, 'ladder square X_phi: vertices (0,c),(s,0),(s+c,s),(c,c+s), admissible, void of B_phi = sin(2phi)/4')
    # (U) sharp region: voids of X_{t0}, X_{pi/2-t0} in (0,S)^2 intersect in K0 exactly
    sq0 = rect(F(0), S, F(0), S)
    v1 = clip_hp(sq0, C, S, S * C)
    v2 = clip_hp(sq0, S, C, S * C)
    both2 = clip_hp(v1, S, C, S * C)
    check(area(both2) == F(36, 175) and area(v1) > area(both2) and area(v2) > area(both2),
          '(U): voids of the two ladder configurations in (0,S)^2 meet exactly in K0 (area 36/175)')


# ============================================================================ B3
def seg_in_poly_len2(A, B, P):
    """squared length of the part of segment AB inside the closed convex polygon P"""
    P = ccw(P)
    t0, t1 = F(0), F(1)
    n = len(P)
    for k in range(n):
        p, q = P[k], P[(k + 1) % n]
        # inside: cross(p,q,z) >= 0 ; z = A + t (B - A)
        fa = (q[0] - p[0]) * (A[1] - p[1]) - (q[1] - p[1]) * (A[0] - p[0])
        fb = (q[0] - p[0]) * (B[1] - p[1]) - (q[1] - p[1]) * (B[0] - p[0])
        if fa < 0 and fb < 0:
            return F(0)
        if fa < 0 <= fb:
            t0 = max(t0, fa / (fa - fb))
        elif fb < 0 <= fa:
            t1 = min(t1, fa / (fa - fb))
    if t1 <= t0:
        return F(0)
    return (t1 - t0) ** 2 * ((B[0] - A[0]) ** 2 + (B[1] - A[1]) ** 2)


def B3(n_pockets=60, n_z=300, seed=77):
    rnd = random.Random(seed)
    entering = viol = near = 0
    worst = F(0)
    for _ in range(n_pockets):
        cd, sd = pyth(F(rnd.randint(50, 950), 1000))      # delta in (0, pi/2)
        a = F(rnd.randint(200, 1000), 1000)
        b = F(rnd.randint(200, 1000), 1000)
        g = F(rnd.choice([0, 0, 1, 5, 20]), 1000)
        f, fp = (cd, sd), (-sd, cd)
        v = (F(0), g)
        p1, p2 = (a, F(0)), (v[0] + b * f[0], v[1] + b * f[1])
        Pi = ccw([(F(0), F(0)), p1, p2, v])
        m2 = (p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2
        if not (m2 < 1 and area(Pi) + (m2 + g * g) / 4 < 1):
            continue
        X = rect(a - 1, a, F(-1), F(0))                   # p1 = top-right vertex of X
        Y = verts(square_from((v[0] + (f[0] + fp[0]) / 2, v[1] + (f[1] + fp[1]) / 2), cd, sd))
        dM = (p2[0] - p1[0], p2[1] - p1[1])
        nu_out = (dM[1], -dM[0])                          # outward normal of M (Pi lies left of p1->p2)
        cen = (sum(p[0] for p in Pi) / len(Pi), sum(p[1] for p in Pi) / len(Pi))
        if nu_out[0] * (cen[0] - p1[0]) + nu_out[1] * (cen[1] - p1[1]) > 0:
            nu_out = (-nu_out[0], -nu_out[1])
        for _ in range(n_z):
            # a vertex of Z pushed through M into Pi, Z's two edges at that vertex pointing outwards
            lam = F(rnd.randint(1, 99), 100)
            dep = F(rnd.randint(0, 400), 1000)
            w = (p1[0] + lam * dM[0] - dep * nu_out[0], p1[1] + lam * dM[1] - dep * nu_out[1])
            u1 = pyth(F(rnd.randint(-1000, 1000), 1000))
            u2 = (-u1[1], u1[0])
            if u1[0] * nu_out[0] + u1[1] * nu_out[1] < 0:
                u1 = (-u1[0], -u1[1])
            if u2[0] * nu_out[0] + u2[1] * nu_out[1] < 0:
                u2 = (-u2[0], -u2[1])
            Z = ccw([w, (w[0] + u1[0], w[1] + u1[1]), (w[0] + u1[0] + u2[0], w[1] + u1[1] + u2[1]),
                     (w[0] + u2[0], w[1] + u2[1])])
            if not (interiors_disjoint(Z, X) and interiors_disjoint(Z, Y)):
                continue
            cov = inter_area(Z, Pi)
            if cov == 0:
                continue
            entering += 1
            bound = (seg_in_poly_len2(p1, p2, Z) + seg_in_poly_len2(v, (F(0), F(0)), Z)) / 4
            if cov > bound:
                viol += 1
            r = cov / bound if bound > 0 else F(10**9)
            worst = max(worst, r)
            if r > F(9, 10):
                near += 1
    return entering, viol, near, worst


# ============================================================================ B4
def cor5_sharp(cd, sd, a):
    b = a * (sd + cd)
    f, fperp, fdown = (cd, sd), (-sd, cd), (sd, -cd)
    Pi = ccw([(F(0), F(0)), (a, F(0)), (b * f[0], b * f[1]), (F(0), F(0))][:3])
    X = rect(a - 1, a, F(-1), F(0))
    Y = verts(square_from(((f[0] + fperp[0]) / 2, (f[1] + fperp[1]) / 2), cd, sd))
    k = (a * cd * f[0], a * cd * f[1])
    Z = ccw([k, (k[0] + f[0], k[1] + f[1]), (k[0] + f[0] + fdown[0], k[1] + f[1] + fdown[1]),
             (k[0] + fdown[0], k[1] + fdown[1])])
    return Pi, X, Y, Z


def B4():
    cd, sd = F(4, 5), F(3, 5)          # tan delta = 3/4
    a = F(1, 2)
    Pi, X, Y, Z = cor5_sharp(cd, sd, a)
    okd = interiors_disjoint(X, Y) and interiors_disjoint(X, Z) and interiors_disjoint(Y, Z)
    void = area(Pi) - inter_area(Z, Pi) - inter_area(X, Pi) - inter_area(Y, Pi)
    check(okd and void == F(3, 50) == a * a / 4 * 2 * sd * cd,
          'Cor. 5 sharp: X, Y, Z pairwise interior-disjoint, void(Pi) = a^2 sin(2delta)/4 = 3/50')
    # Cor. 6 central contact: both sides; minus side = reflection x -> -x with angle pi/2 - delta
    refl = lambda P: ccw([(-p[0], p[1]) for p in P])
    PiM, XM, YM, ZM = cor5_sharp(sd, cd, a)          # omega_- = pi/2 - delta in the reflected frame
    PiM, XM, ZM = refl(PiM), refl(XM), refl(ZM)
    YM = refl(YM)
    same_X = set(X) == set(XM)
    same_Y = set(Y) == set(YM)
    sqs = [X, Y, Z, ZM]
    okp = all(interiors_disjoint(sqs[i], sqs[j]) for i in range(4) for j in range(i + 1, 4))
    vo = sum(area(R) - sum(inter_area(Q, R) for Q in sqs) for R in (Pi, PiM))
    check(same_X and same_Y and okp and inter_area(Pi, PiM) == 0 and vo == F(3, 25),
          'Cor. 6 central contact: X, Y, Z+, Z- pairwise interior-disjoint, void(Pi+ u Pi-) = sin(2delta)/8 = 3/25')
    # identities of Cor. 5 at random rational points (general g)
    rnd = random.Random(11)
    okI = True
    for _ in range(200):
        cd, sd = pyth(F(rnd.randint(1, 999), 1000))
        a, b, g = F(rnd.randint(1, 1000), 1000), F(rnd.randint(1, 1000), 1000), F(rnd.randint(0, 100), 1000)
        v = (F(0), g)
        p2 = (b * cd, g + b * sd)
        Pi = ccw([(F(0), F(0)), (a, F(0)), p2, v])
        M2 = (a - p2[0]) ** 2 + p2[1] ** 2
        Fv = a * b / 2 * (sd + cd) - (a * a + b * b) / 4
        okI = okI and area(Pi) == (a * b * sd + a * g + b * g * cd) / 2
        okI = okI and M2 == a * a + b * b - 2 * a * b * cd + 2 * g * b * sd + g * g
        okI = okI and area(Pi) - (M2 + g * g) / 4 == Fv + g / 2 * (a + b * (cd - sd)) - g * g / 2
    check(okI, 'Cor. 5 identities |Pi|, |M|^2, |Pi| - (|M|^2+g^2)/4 (200 exact random cases)')
    # Cor. 6 constants on an exact grid: a <= 7/10, g <= 1/100, b = a(s+c)
    okC, worstM, worstA = True, F(0), F(0)
    for tt in range(1, 100):
        cw, sw = pyth(F(tt, 100))                     # omega = 2 atan(tt/100) in (0, pi/2)
        for a in (F(1, 100), F(1, 4), F(1, 2), F(69, 100), F(7, 10)):
            for g in (F(0), F(1, 1000), F(1, 100)):
                b = a * (sw + cw)
                M2 = 2 * a * a * sw * sw + 2 * g * b * sw + g * g
                ar = a * a * sw * (2 * sw + cw) / 2 + g / 2 * (a + b * cw + b * sw) + g * g / 2
                val = a * a / 4 * 2 * sw * cw + g / 2 * (a + b * cw - b * sw) - g * g / 2
                okC = okC and M2 < 1 and ar < 1 and b <= 1 and val >= a * a / 4 * 2 * sw * cw - g / 2
                worstM, worstA = max(worstM, M2), max(worstA, ar)
    check(okC, f'Cor. 6: |M|^2 < 1 (max {fl(worstM, 6)}), area condition < 1 (max {fl(worstA, 6)}), '
               f'void >= a^2 sin(2w)/4 - g/2 on 1485 exact grid points')
    check(F(49, 100) + 0 <= F(1, 2) and F(49, 400) * F(24, 25) - F(1, 1000) == F(583, 5000),
          'min(abar+^2 + abar-^2) = 49/100 (one side capped), pi_c = (49/400)(24/25) - 1/1000 = 583/5000')


# ============================================================================ B6
def B6():
    eps = F(1, 64)
    S, C = F(3, 5), F(4, 5)
    kap = F(36, 175) - F(6, 5) * eps + F(7, 4) * eps * eps
    P = S * C / (S + C)
    Kp = clip_hp(clip_hp([(F(0), F(0)), (S, F(0)), (P, P), (F(0), S)], F(-1), F(0), -eps), F(0), F(-1), -eps)
    check(kap == F(537289, 2867200) == area(Kp), 'kappa = 36/175 - 6/5 eps + 7/4 eps^2 = 537289/2867200 = |K\'|')
    ks = F(6, 25) * (1 - F(35, 12) * eps) ** 2
    check(ks == F(537289, 2457600), 'kappa_s = (6/25)(1 - 35/12 eps)^2 = 537289/2457600')
    # kappa_s is the minimum over orientations in [t0, pi/2 - t0] (exact grid of rational orientations)
    mn = None
    for k in range(0, 201):
        t = F(1, 3) + (F(1, 2) - F(1, 3)) * F(k, 200)       # 2 atan(1/3) = t0, 2 atan(1/2) = pi/2 - t0
        c, s = pyth(t)
        val = s * c / 2 * (1 - eps / s - eps / c) ** 2
        mn = val if mn is None else min(mn, val)
    check(pyth(F(1, 3)) == (F(4, 5), F(3, 5)) and pyth(F(1, 2)) == (F(3, 5), F(4, 5)) and mn == ks,
          'min over 201 exact orientations in [t0, pi/2-t0] of the (S) area with slits eps0 is kappa_s (at the ends)')
    v0 = F(1, 4) * (F(24, 25) - F(128, 4097)) - F(1, 8)
    ve = F(1, 4) * (F(24, 25) - F(128, 4097))
    check(v0 == F(87831, 819400) and ve == F(23782, 102425), 'v0 = 87831/819400, ve = 23782/102425')
    pic = F(583, 5000)
    check(pic > v0 and ks > kap, 'pi_c > v0 and kappa_s > kappa')
    h = F(6686, 10000)
    psi = lambda L, h: L * L * h / (2 * (L + 2 * h))
    ps = psi(V, h)
    B = V * V - 17
    tab = {}
    for k in range(4):
        row = []
        for c in (0, 1, 2, 4, 6, 8, 10):
            m = 0
            while not (k * ps + m * v0 + c * kap > B):
                m += 1
            row.append(m)
        tab[k] = row
    exp = {0: [46, 44, 42, 39, 35, 32, 28], 1: [35, 33, 31, 28, 24, 21, 17], 2: [23, 21, 20, 16, 13, 9, 6],
           3: [12, 10, 8, 5, 1, 0, 0]}
    check(tab == exp, f'threshold table reproduced exactly: {tab}')
    # k = 4: psi alone?
    check(4 * ps > B, f'k = 4 all-apex walls alone exceed: 4 psi* = {fl(4 * ps)} > {fl(B)}')
    # monotonicity of L^2 - k psi(L,h*) on [4, V] (derivative >= 2L - 2h > 0): exact derivative bound
    okm = True
    for j in range(0, 101):
        L = 4 + (V - 4) * F(j, 100)
        dpsi = h / 2 * (L * L + 4 * h * L) / (L + 2 * h) ** 2
        okm = okm and 0 < dpsi <= h / 2 and 2 * L - 4 * dpsi > 0
    check(okm, 'd/dL (L^2 - k psi(L,h*)) >= 2L - 4 h/2 > 0 for k <= 4 (exact at 101 points; analytic in VOIDBUDGET)')
    # K' and the (S) region lie in (eps0, 3/5)^2 subset of the box (eps0, 4/5)^2
    check(all(eps <= p[0] <= S and eps <= p[1] <= S for p in Kp), "K' inside [eps0, 3/5]^2")


if __name__ == '__main__':
    print('B1  Lemma 1: exact infimum of admissible translates (tests, not proofs)')
    feas, viol, tight, worst = B1()
    check(viol == 0 and feas > 1000, f'{feas} feasible (instance, m\') cases, {viol} violations, {tight} with inf m = sc exactly, '
                                     f'min(inf m - sc) = {fl(worst, 8)}')
    feas2, viol2, _, worst2 = B1(n_iter=600, seed=3, violate_b=True)
    check(viol2 > 0, f'control: with alpha > sin phi1 ((b) violated) the tester finds {viol2} violations '
                     f'in {feas2} cases (min {fl(worst2, 6)})')
    print('B2  Lemma 2 / Theorem 3 algebra and sharpness')
    B2()
    print('B3  Lemma 4 on contact pockets: seeded random intruders (tests, not proofs)')
    ent, viol, near, worst = B3()
    check(viol == 0 and ent > 100, f'{ent} intruders entering Pi, {viol} violations, {near} above 90% of the bound, '
                                   f'max ratio {fl(worst, 4)}')
    print('B4  Corollaries 5 and 6')
    B4()
    print('B6  Corollary 8 constants and table')
    B6()
    print('VERDICT (B-checks):', 'PASS' if not FAIL else f'FAIL {FAIL}')
