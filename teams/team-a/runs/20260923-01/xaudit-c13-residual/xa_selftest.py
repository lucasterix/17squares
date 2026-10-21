"""xa_selftest.py -- self-tests of the adversary kernel (xk.py, xa_rs.py) against exact geometry.

T1  trapezoid chord formula == exact polygon chord (rational rotations, random offsets);
T2  xa_rs integer chord lower bound <= exact chord for random tilt cells, height cells, centres in
    the cell, rotations 2 atan(tau) with tau verified inside the tilt cell, and lines;
T3  Lemma INNER (own variant): the eroded inner rectangle lies in the unit square for random
    rotations in the tilt cell and random centres in the centre box (exact vertex tests);
T4  separating-axis test == exact clipping-area test on random rectangle pairs (touching included);
T5  the RS certificate does not refute the exact W-RS witness cells (soundness control) and does
    refute an obviously infeasible cell.
prints XA_SELFTEST PASS
"""
from fractions import Fraction as Fr
import random, math
from xk import V, s, d, h, gamma, tilt, tau_below, tau_above, cs, rect, square_poly, interiors_meet
import xa_rs

def exact_hchord(cx, cy, c, sn, yline):
    P = square_poly(cx, cy, c, sn)
    xs = []
    for i in range(4):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % 4]
        if (y1 - yline) * (y2 - yline) < 0:
            xs.append(x1 + (yline - y1) * (x2 - x1) / (y2 - y1))
        elif y1 == yline:
            xs.append(x1)
    return (max(xs) - min(xs)) if len(xs) >= 2 else Fr(0)

def t1(rnd):
    for _ in range(400):
        tau = Fr(rnd.randrange(1, 4000), 10000)            # tilts up to ~43.6 deg
        c, sn = cs(tau)
        if sn > c:
            continue
        w = c + sn
        u = Fr(rnd.randrange(-700, 700), 1000)
        ex = exact_hchord(Fr(0), Fr(0), c, sn, u)
        fo = min(1 / c, (w / 2 - abs(u)) / (sn * c)) if abs(u) < w / 2 else Fr(0)
        assert ex == fo, (tau, u, ex, fo)
    return 400

def t2(rnd):
    n = 0
    for _ in range(300):
        a = Fr(rnd.randrange(89, 1250), 100); b = a + Fr(rnd.randrange(1, 600), 100)
        if b > Fr(25, 2): b = Fr(25, 2)
        if b <= a: continue
        T = xa_rs.TiltCell(a, b)
        # a rotation inside [a,b]
        lo, hi = tau_above(a), tau_below(b)
        if lo >= hi: continue
        tau = lo + (hi - lo) * Fr(rnd.randrange(0, 1001), 1000)
        c, sn = cs(tau)
        ylo = rnd.randrange(0, 4 * xa_rs.G); yhi = ylo + rnd.randrange(1, xa_rs.G // 4)
        y = Fr(ylo, xa_rs.G) + Fr(yhi - ylo, xa_rs.G) * Fr(rnd.randrange(0, 1001), 1000)
        cline = y + Fr(rnd.randrange(-800, 800), 1000)
        cl = (cline * xa_rs.G).numerator // (cline * xa_rs.G).denominator
        chh = -((-(cline * xa_rs.G).numerator) // (cline * xa_rs.G).denominator)
        U = max(chh - ylo, yhi - cl)
        best = T.P
        for (A, Rn) in T.pairs:
            val = A - (-((-U * Rn) >> xa_rs.RB))
            best = min(best, val)
        best = max(best, 0)
        ex = exact_hchord(Fr(0), y, c, sn, cline)
        assert Fr(best, xa_rs.S) <= ex, (a, b, tau, y, cline, best, ex)
        n += 1
    return n

def t3(rnd):
    n = 0
    for _ in range(300):
        a = Fr(rnd.randrange(89, 1250), 100); b = a + Fr(rnd.randrange(1, 1100), 100)
        if b > 44: continue
        T = tilt(a, b)
        lo, hi = tau_above(a), tau_below(b)
        if lo >= hi: continue
        tau = lo + (hi - lo) * Fr(rnd.randrange(0, 1001), 1000)
        c, sn = cs(tau)
        sg = rnd.choice((1, -1))
        rx = Fr(rnd.randrange(0, 400), 10000); ry = Fr(rnd.randrange(0, 400), 10000)
        x0 = Fr(rnd.randrange(0, 4000), 1000); y0 = Fr(rnd.randrange(0, 4000), 1000)
        n1 = (T.cphi, sg * T.sphi); n2 = (-sg * T.sphi, T.cphi)
        a1 = T.lam / 2 - rx * abs(n1[0]) - ry * abs(n1[1])
        a2 = T.lam / 2 - rx * abs(n2[0]) - ry * abs(n2[1])
        if a1 <= 0 or a2 <= 0: continue
        K = rect(x0, y0, n1, n2, a1, a2)
        zx = x0 + rx * Fr(rnd.randrange(-100, 101), 100); zy = y0 + ry * Fr(rnd.randrange(-100, 101), 100)
        e1 = (c, sg * sn); e2 = (-sg * sn, c)
        for (px, py) in K:
            assert abs((px - zx) * e1[0] + (py - zy) * e1[1]) <= Fr(1, 2)
            assert abs((px - zx) * e2[0] + (py - zy) * e2[1]) <= Fr(1, 2)
        n += 1
    return n

def clip_area(P, Q):
    """exact area of P n Q (convex, Q counter-clockwise) by Sutherland-Hodgman"""
    R = P
    m = len(Q)
    for i in range(m):
        (x1, y1), (x2, y2) = Q[i], Q[(i + 1) % m]
        out = []
        k = len(R)
        for j in range(k):
            A = R[j]; B = R[(j + 1) % k]
            fa = (x2 - x1) * (A[1] - y1) - (y2 - y1) * (A[0] - x1)
            fb = (x2 - x1) * (B[1] - y1) - (y2 - y1) * (B[0] - x1)
            if fa >= 0: out.append(A)
            if (fa > 0 > fb) or (fa < 0 < fb):
                t = fa / (fa - fb)
                out.append((A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1])))
        R = out
        if len(R) < 3:
            return Fr(0)
    return abs(sum(R[j][0] * R[(j + 1) % len(R)][1] - R[(j + 1) % len(R)][0] * R[j][1] for j in range(len(R)))) / 2

def t4(rnd):
    n = 0; touch = 0
    for _ in range(600):
        taus = [Fr(rnd.randrange(0, 5), 10), Fr(rnd.randrange(0, 5), 10)]
        P = rect(Fr(rnd.randrange(0, 20), 10), Fr(rnd.randrange(0, 20), 10), cs(taus[0]), (-cs(taus[0])[1], cs(taus[0])[0]),
                 Fr(rnd.randrange(1, 8), 10), Fr(rnd.randrange(1, 8), 10))
        Q = rect(Fr(rnd.randrange(0, 20), 10), Fr(rnd.randrange(0, 20), 10), cs(taus[1]), (-cs(taus[1])[1], cs(taus[1])[0]),
                 Fr(rnd.randrange(1, 8), 10), Fr(rnd.randrange(1, 8), 10))
        ar = clip_area(P, Q)
        assert (ar > 0) == interiors_meet(P, Q), (P, Q, ar)
        n += 1
    # touching axis-parallel boxes share an edge: zero area, no interior intersection
    A = [(Fr(0), Fr(0)), (Fr(1), Fr(0)), (Fr(1), Fr(1)), (Fr(0), Fr(1))]
    B = [(Fr(1), Fr(0)), (Fr(2), Fr(0)), (Fr(2), Fr(1)), (Fr(1), Fr(1))]
    assert not interiors_meet(A, B) and clip_area(A, B) == 0
    return n

def t5():
    import json, os
    D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'c13-residual', 'rs_witnesses.json')))
    tau = Fr(1, 10)
    for key, rec in D.items():
        m = tuple(int(ch) for ch in key)
        R = xa_rs.RS(m, [(Fr(559, 50), 12), (Fr(87, 10), 12), (Fr(31, 5), 12), (Fr(89, 100), 12)], 64, 0)
        tot = 0
        for i, y in enumerate(rec['heights']):
            y = Fr(y)
            lo = (y * xa_rs.G).numerator // (y * xa_rs.G).denominator
            T = R.tcell(i, 0, 0)
            assert T.ylo <= lo <= T.yhi
            tot += R.vec(i, (0, 0, lo, lo + 1))
        assert not (tot + R.offset) & R.mask, key      # the witness cell must NOT be refuted
    # an infeasible cell: all four squares centred on the middle of band 0 with profile 3000? use 0003
    R = xa_rs.RS((0, 0, 0, 3), [(Fr(12), Fr(49, 4))] * 4, 64, 0)
    y = s * Fr(1, 2) + d / 2 + Fr(1, 3)
    lo = (y * xa_rs.G).numerator // (y * xa_rs.G).denominator
    tot = sum(R.vec(i, (0, 0, lo, lo + 1)) for i in range(4))
    assert (tot + R.offset) & R.mask
    return True

if __name__ == '__main__':
    rnd = random.Random(20260923)
    print('T1 chord formula == polygon chord:', t1(rnd))
    print('T2 integer lower bound <= exact chord:', t2(rnd))
    print('T3 inner rectangle inside square:', t3(rnd))
    print('T4 SAT == clipping area:', t4(rnd))
    print('T5 W-RS cells not refuted, infeasible cell refuted:', t5())
    print('XA_SELFTEST PASS')
