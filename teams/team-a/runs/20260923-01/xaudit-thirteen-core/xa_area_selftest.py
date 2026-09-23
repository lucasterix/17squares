"""xa_area_selftest.py -- self-tests of the auditor's area routine (xa_area.square_area).
(1) weight 'one' gives the exact area (2r)^2;  (2) agreement, exact, with a second routine of the
auditor (cell-by-cell half-plane clipping written here, different from the slice integral) on
random rational squares, for both weights;  (3) float Monte Carlo sanity (labelled, not proof).
Replay: /opt/homebrew/bin/python3 xa_area_selftest.py  -> XA_AREA_SELFTEST PASS
"""
import random
from fractions import Fraction as F
from xa_area import square_area, make_weight, fl, PHI_EDGE, THIRD
from xa_kernel import S as SP, D as DG, H as HB


def clip_halfplane(poly, a, b, c):
    """keep a*x + b*y <= c."""
    out = []
    n = len(poly)
    for i in range(n):
        P, Q = poly[i], poly[(i + 1) % n]
        fp = a * P[0] + b * P[1] - c
        fq = a * Q[0] + b * Q[1] - c
        if fp <= 0:
            out.append(P)
        if (fp < 0 < fq) or (fq < 0 < fp):
            t = fp / (fp - fq)
            out.append((P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1])))
    return out


def poly_area(poly):
    if len(poly) < 3:
        return F(0)
    s = F(0)
    for i in range(len(poly)):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % len(poly)]
        s += x0 * y1 - x1 * y0
    return abs(s) / 2


def rect_area(poly, x0, x1, y0, y1):
    p = clip_halfplane(poly, F(-1), F(0), -x0)
    p = clip_halfplane(p, F(1), F(0), x1)
    p = clip_halfplane(p, F(0), F(-1), -y0)
    p = clip_halfplane(p, F(0), F(1), y1)
    return poly_area(p)


def second_routine(cx, cy, r, C, Sn, kind):
    u = (C, Sn)
    v = (-Sn, C)
    poly = [(cx + r * (a * u[0] + b * v[0]), cy + r * (a * u[1] + b * v[1]))
            for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    if kind == "uniform":
        pieces = [(F(0), HB, F(1))]
    else:
        pieces = [(i * THIRD, (i + 1) * THIRD, PHI_EDGE[i]) for i in range(3)]
    tot = F(0)
    for k in range(fl(min(xs) - DG, SP) - 1, fl(max(xs) - DG, SP) + 2):
        for l in range(fl(min(ys) - DG, SP) - 1, fl(max(ys) - DG, SP) + 2):
            for (a0, a1, pa) in pieces:
                for (b0, b1, pb) in pieces:
                    X0 = DG + k * SP + a0
                    X1 = DG + k * SP + a1
                    Y0 = DG + l * SP + b0
                    Y1 = DG + l * SP + b1
                    if X1 <= min(xs) or X0 >= max(xs) or Y1 <= min(ys) or Y0 >= max(ys):
                        continue
                    tot += pa * pb * rect_area(poly, X0, X1, Y0, Y1)
    return tot


def main():
    rnd = random.Random(20260923)
    one = make_weight("one")
    for _ in range(50):
        tau = F(rnd.randint(1, 4000), 10000)
        C = (1 - tau * tau) / (1 + tau * tau)
        Sn = 2 * tau / (1 + tau * tau)
        r = F(rnd.randint(3000, 5000), 10000)
        cx, cy = F(rnd.randint(0, 10 ** 6), 10 ** 5), F(rnd.randint(0, 10 ** 6), 10 ** 5)
        assert square_area(cx, cy, r, C, Sn, one) == 4 * r * r
    n = 0
    for kind in ("uniform", "edge"):
        w = make_weight(kind)
        for _ in range(150):
            tau = F(rnd.randint(1, 4100), 10000)
            C = (1 - tau * tau) / (1 + tau * tau)
            Sn = 2 * tau / (1 + tau * tau)
            r = F(rnd.randint(4000, 5000), 10000)
            cx, cy = F(rnd.randint(0, 5 * 10 ** 5), 10 ** 5), F(rnd.randint(0, 5 * 10 ** 5), 10 ** 5)
            a1 = square_area(cx, cy, r, C, Sn, w)
            a2 = second_routine(cx, cy, r, C, Sn, kind)
            assert a1 == a2, (kind, cx, cy, r, tau, float(a1), float(a2))
            n += 1
    # float Monte Carlo sanity (HEURISTIC; not part of any certificate)
    w = make_weight("uniform")
    tau = F(1, 10)
    C = (1 - tau * tau) / (1 + tau * tau)
    Sn = 2 * tau / (1 + tau * tau)
    cx, cy, r = F(123, 100), F(77, 50), F(1, 2)
    ex = float(square_area(cx, cy, r, C, Sn, w))
    hits = 0
    N = 200000
    for _ in range(N):
        x, y = rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5)
        X = float(cx) + x * float(C) - y * float(Sn)
        Y = float(cy) + x * float(Sn) + y * float(C)
        if ((X - float(DG)) % float(SP)) < float(HB) and ((Y - float(DG)) % float(SP)) < float(HB):
            hits += 1
    mc = hits / N
    assert abs(mc - ex) < 0.005, (mc, ex)
    print("exact agreements:", n, " MC", round(mc, 4), "exact", round(ex, 4))
    print("XA_AREA_SELFTEST PASS")


if __name__ == "__main__":
    main()
