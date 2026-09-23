#!/usr/bin/env python
"""adv_rules.py -- exact tests of the rule-class theorems of OFFSET.tex (worker dtl-offset-adv).

Own code, stdlib + Fraction only; imports nothing from dtl-offset. Never run with -O.

For every tilt in a list (E1-class tilts theta#, theta*, Pythagorean folds 2 atan(k/64),
k=1..26, and extreme folds), in all 8 representations (+-cos, +-sin, swapped) and for a
grid of rational points plus near-boundary points:

 T3  axis pair: "m certified by some valid rule on one vertical + one horizontal line"
     is decided DIRECTLY (exists t with |t-m|_inf <= p and t+[-p,p]^2 in int Q, p the
     plateau half-width; min over the box of a convex piecewise-linear function by
     vertex enumeration) and compared with the closed formula m in int Z.
 T6  diagonal pair: same with the diamond {|u+v|,|u-v| <= S_m}; compared with int D.
 P7  oblique pairs: the minimal plateau core of each of the 4 axis+diagonal pairs has a
     vertex outside int Q (so no nonempty valid core, concurrent or not).
 T10 three concurrent lines: for every interior test point, the triple named in
     Theorem 10 (sigma if |m_x|>=|m_y| in the +a frame, delta otherwise; mirrored for -a)
     gives P(m) inside int Q (all vertices strictly inside). Teeth: the wrong triple and
     a 1/1000-enlarged window must fail somewhere.
 AREA |Q \\ Z| = 4 p^2 sin 2a exactly; O and Z incomparable.
 T12 (superseded offset theorem) polynomial identities checked at 12 points (degree <= 8).
Usage: python adv_rules.py [N]   (grid N x N per quadrant; default 16)
"""
from fractions import Fraction as F
import sys
import adv_roff as A

H = F(1, 2)


def pyth(t):
    return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)


def base_tilts():
    out = [('theta#_B', F(2591705640, 4048425529), F(3110114329, 4048425529)),
           ('theta#_C', F(7833770755, 9760858117), F(5822919108, 9760858117)),
           ('theta*_B', F(2436, 3805), F(2923, 3805)),
           ('theta*_C', F(15051, 18749), F(11180, 18749))]
    for k in range(1, 27):
        c, s = pyth(F(k, 64))
        out.append(('2atan(%d/64)' % k, c, s))
    for t in (F(1, 1000), F(41, 100), F(207, 500)):
        c, s = pyth(t)
        out.append(('2atan(%s)' % t, c, s))
    return out


def variants(c, s):
    return [(c, s), (c, -s), (-c, s), (-c, -s), (s, c), (s, -c), (-s, c), (-s, -c)]


class Tilt:
    def __init__(self, co, si):
        self.co, self.si = co, si
        C, S = abs(co), abs(si)
        self.Cm, self.Sm = max(C, S), min(C, S)
        self.p = (self.Cm - self.Sm) / 2                 # axis plateau half-width
        self.w2 = (self.Cm + self.Sm) / 2                # axis support half-width
        self.rho = (C + S) / 2 - abs(C - S) * C * S
        self.rd = self.Cm - self.Sm * (self.Cm ** 2 - self.Sm ** 2)
        # +a frame iff theta = +fold (mod pi/2)
        self.plus = ((co * si > 0) == (C > S))
        self.q = dict(cx=F(0), cy=F(0), c=co, s=si)

    def f(self, v):
        return (self.co * v[0] + self.si * v[1], -self.si * v[0] + self.co * v[1])

    def g(self, v):
        f1, f2 = self.f(v)
        return max(abs(f1), abs(f2))

    def inQ(self, v):
        return self.g(v) < H


def min_g_over(T, poly):
    """min over the convex polygon of g(t) = max(|<t,n1>|,|<t,n2>|) (vertex enumeration)."""
    cands = list(poly)
    n1 = (T.co, T.si)
    n2 = (-T.si, T.co)
    lines = [(n1[0] - n2[0], n1[1] - n2[1]), (n1[0] + n2[0], n1[1] + n2[1])]  # l1 = +-l2
    m = len(poly)
    for (a, b) in lines:
        for k in range(m):
            P, Q = poly[k], poly[(k + 1) % m]
            fp = a * P[0] + b * P[1]
            fq = a * Q[0] + b * Q[1]
            if (fp < 0 < fq) or (fq < 0 < fp):
                lam = fp / (fp - fq)
                cands.append((P[0] + lam * (Q[0] - P[0]), P[1] + lam * (Q[1] - P[1])))
    inside = all((poly[(k + 1) % m][0] - poly[k][0]) * (0 - poly[k][1])
                 - (poly[(k + 1) % m][1] - poly[k][1]) * (0 - poly[k][0]) >= 0 for k in range(m))
    if inside:
        cands.append((F(0), F(0)))
    best = min(cands, key=T.g)
    return T.g(best), best


def cert_axis(T, m):
    p = T.p
    box = [(m[0] - p, m[1] - p), (m[0] + p, m[1] - p), (m[0] + p, m[1] + p), (m[0] - p, m[1] + p)]
    val, t = min_g_over(T, box)
    ok = val < T.Sm ** 2
    if ok:   # direct witness: the four corners of t + [-p,p]^2 strictly inside Q
        assert all(T.inQ((t[0] + a * p, t[1] + b * p)) for a in (-1, 1) for b in (-1, 1))
    return ok


def cert_diag(T, m):
    s = T.Sm
    dia = [(m[0] + s, m[1]), (m[0], m[1] + s), (m[0] - s, m[1]), (m[0], m[1] - s)]  # |u+-v|<=s
    val, t = min_g_over(T, dia)
    ok = val < H - T.Sm * T.Cm
    if ok:
        assert all(T.inQ((t[0] + d[0], t[1] + d[1])) for d in [(s, 0), (0, s), (-s, 0), (0, -s)])
    return ok


def inZ(T, m):
    return T.inQ(m) and abs(m[0]) < T.rho and abs(m[1]) < T.rho


def inD(T, m):
    return T.inQ(m) and abs(m[0] + m[1]) < T.rd and abs(m[0] - m[1]) < T.rd


def P_poly(T, m, fam, enlarge=F(0)):
    X = max(abs(m[0]), T.p) + enlarge
    Y = max(abs(m[1]), T.p) + enlarge
    poly = [(-X, -Y), (X, -Y), (X, Y), (-X, Y)]
    if fam == 'sigma':
        S = max(abs(m[0] + m[1]), T.Sm) + enlarge
        assert S < T.Cm or enlarge
        poly = A.clip(A.clip(poly, 1, 1, S), -1, -1, S)
    else:
        D = max(abs(m[0] - m[1]), T.Sm) + enlarge
        assert D < T.Cm or enlarge
        poly = A.clip(A.clip(poly, 1, -1, D), -1, 1, D)
    assert X < T.w2 or enlarge
    return poly


def P_inside(T, poly):
    return all(T.inQ(v) for v in poly)


def test_points(T, N):
    pts = []
    R = T.w2
    for i in range(-N, N + 1):
        for j in range(-N, N + 1):
            pts.append((R * F(i, N), R * F(j, N)))
    Qv = A.square_poly(T.q)
    Z = A.pieces(T.q)['Z']
    D = A.pieces(T.q)['D']
    specials = list(Qv) + list(Z) + list(D)
    for poly in (Qv, Z, D):
        for k in range(len(poly)):
            P, Q = poly[k], poly[(k + 1) % len(poly)]
            specials.append(((P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2))
    for v in specials:
        for k in (1, 2, 3, 6, 10, 15):
            for lam in (1 - F(1, 10 ** k), 1 + F(1, 10 ** k)):
                pts.append((lam * v[0], lam * v[1]))
    # case-split lines of Theorem 10
    for y in [T.p * F(k, 7) for k in range(-10, 11)]:
        pts += [(T.p, y), (-T.p, y), (y, T.p), (y, -T.p), (y, y), (y, -y)]
    for x in [T.w2 * F(k, 9) for k in range(-9, 10)]:
        pts += [(x, T.Sm - x), (x, -T.Sm - x), (x, x - T.Sm), (x, x + T.Sm)]
    return pts


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 16
    tot = dict(pts=0, Qpts=0, z_eq=0, d_eq=0, t10=0, wrong_fail=0, enl_fail=0, notZ=0)
    for name, c0, s0 in base_tilts():
        for (co, si) in variants(c0, s0):
            T = Tilt(co, si)
            if T.Sm == 0 or T.Cm == T.Sm:
                continue
            pcs = A.pieces(T.q)
            # AREA and incomparability
            aQ = A.area2(A.square_poly(T.q))
            aZ = A.area2(pcs['Z'])
            assert aQ == 2
            assert (aQ - aZ) / 2 == 4 * T.p ** 2 * (2 * T.Sm * T.Cm), name
            aZO = A.area2(A.intersect(pcs['Z'], pcs['O']))
            assert aZO < aZ and aZO < A.area2(pcs['O']), name
            # P7: minimal oblique cores contain a point outside int Q
            for ax in ('x', 'y'):
                for fam in ('sigma', 'delta'):
                    box = ([(-T.p, -10), (T.p, -10), (T.p, 10), (-T.p, 10)] if ax == 'x'
                           else [(-10, -T.p), (10, -T.p), (10, T.p), (-10, T.p)])
                    if fam == 'sigma':
                        core = A.clip(A.clip(box, 1, 1, T.Sm), -1, -1, T.Sm)
                    else:
                        core = A.clip(A.clip(box, 1, -1, T.Sm), -1, 1, T.Sm)
                    assert any(not T.inQ(v) for v in core), (name, co, si, ax, fam)
            for m in test_points(T, N):
                tot['pts'] += 1
                ca = cert_axis(T, m)
                zz = inZ(T, m)
                assert ca == zz, ('T3 mismatch', name, co, si, m, ca, zz)
                tot['z_eq'] += 1
                cd = cert_diag(T, m)
                dd = inD(T, m)
                assert cd == dd, ('T6 mismatch', name, co, si, m, cd, dd)
                tot['d_eq'] += 1
                if not T.inQ(m):
                    continue
                tot['Qpts'] += 1
                if not zz and not dd:
                    tot['notZ'] += 1
                ax, ay = abs(m[0]), abs(m[1])
                fams = []
                if ax >= ay:
                    fams.append('sigma' if T.plus else 'delta')
                if ay >= ax:
                    fams.append('delta' if T.plus else 'sigma')
                for fam in fams:
                    assert P_inside(T, P_poly(T, m, fam)), ('T10 FAIL', name, co, si, m, fam)
                    tot['t10'] += 1
                    if not P_inside(T, P_poly(T, m, fam, enlarge=F(1, 1000))):
                        tot['enl_fail'] += 1
                if ax != ay:
                    wrong = 'delta' if fams[0] == 'sigma' else 'sigma'
                    if not P_inside(T, P_poly(T, m, wrong)):
                        tot['wrong_fail'] += 1
    print('T3/T6: points', tot['pts'], '; axis-pair certification == int Z at all;',
          'diagonal-pair certification == int D at all')
    print('interior points', tot['Qpts'], '; of these outside int Z and int D (2-line tips):', tot['notZ'])
    print('T10: stated triple valid at', tot['t10'], 'point/triple checks (all);',
          'teeth: wrong triple fails at', tot['wrong_fail'], ', 1/1000-enlarged P fails at', tot['enl_fail'])
    print('P7: every minimal oblique core has a vertex outside int Q (all tilts, all 8 representations)')
    print('AREA: |Q \\ Z| = 4 p^2 sin 2a exactly; Z and O incomparable (all)')
    # T12 identities (superseded theorem), exact at 12 rational points
    for k in range(1, 13):
        t = F(k, 31)
        c, s = pyth(t)
        p = (c - s) / 2
        rho = p + s * s * (c + s)
        cos2a = c * c - s * s
        lamL = -c * p * cos2a + s * rho
        lamR = -s * p * (2 - cos2a) + c * rho
        gL = lamL - (c * c - s * s) + H
        gR = lamR - c * (c - s) + H
        kk = 1 + 2 * t + t ** 2 + 4 * t ** 3 - t ** 4 + 2 * t ** 5 - t ** 6
        assert (1 + t * t) ** 4 * gR == 8 * t * t * (1 + t * t) ** 2
        assert (1 + t * t) ** 4 * gL == (t * t + 4 * t - 1) * kk
        assert rho == (c + s) / 2 - (c - s) * c * s
    print('T12: both polynomial identities hold at 12 points (degree <= 8: identities proved)')
    t12_construction()
    print('RULES-ADV: ALL CHECKS PASSED')


def t12_construction():
    """Theorem 12 (superseded): E(m) = conv{m, m-v1, m-v2} inside int Q_a for m in the top
    tip (interior of Delta plus its base), iff tan a > 1/2 (failure exhibited otherwise)."""
    good = bad_tilts = 0
    for k in range(1, 27):
        c, s = pyth(F(k, 64))
        T = Tilt(c, s)                         # theta = a frame (c > s > 0)
        p = (c - s) / 2
        rho = p + s * s * (c + s)
        assert rho == T.rho
        cos2a = c * c - s * s
        T0 = (p, (c + s) / 2)
        PL = (-p * cos2a, rho)
        PR = (p * (2 - cos2a), rho)
        assert T.f(PL)[1] == H and T.f(PR)[0] == H and T.f(T0) == (H, H)
        v1, v2 = (F(0), 2 * p), (2 * p, 2 * p)
        pts = []
        for i in range(0, 13):
            for j in range(0, 13 - i):
                l0 = F(i, 13)
                l1 = F(j, 13)
                l2 = 1 - l0 - l1
                if l0 == 0 and (l1 == 0 or l2 == 0):
                    continue                    # base endpoints P_L, P_R lie on the boundary
                if l0 > 0 and (l1 == 0 or l2 == 0):
                    continue                    # the two upper edges lie on the boundary
                pts.append((l0 * T0[0] + l1 * PL[0] + l2 * PR[0], l0 * T0[1] + l1 * PL[1] + l2 * PR[1]))
        cen = ((T0[0] + PL[0] + PR[0]) / 3, (T0[1] + PL[1] + PR[1]) / 3)
        for V in (T0, PL, PR):
            for e in range(1, 13):
                lam = F(1, 10 ** e)
                pts.append((V[0] + lam * (cen[0] - V[0]), V[1] + lam * (cen[1] - V[1])))
        ok = True
        for m in pts:
            assert T.inQ(m)
            if not (T.inQ((m[0] - v1[0], m[1] - v1[1])) and T.inQ((m[0] - v2[0], m[1] - v2[1]))):
                ok = False
        if 2 * s > c:
            assert ok, ('T12 fails', k)
            good += 1
        else:
            assert not ok, ('T12 unexpectedly holds', k)
            bad_tilts += 1
    print('T12 construction: E(m) inside int Q at all tip points for', good,
          'folds with tan a > 1/2; fails for all', bad_tilts, 'folds with tan a <= 1/2 (as remarked)')


if __name__ == '__main__':
    main()
