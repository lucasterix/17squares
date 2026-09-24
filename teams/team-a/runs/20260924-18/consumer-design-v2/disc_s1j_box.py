"""disc_s1j_box.py -- DISCOVERY ONLY (floats; not evidence).  Team A run 20260924-18, consumer-design-v2.

Estimate F* = max over (T0 in Z(I_a) x I_a, T1 in Z(I_b) x I_b, token centres in Fix boxes) of the minimum slack
of the S1J model plus the T-T full-square separation (exact SAT form, fixed frames):
   typing boxes of both T (own f), T-T SAT gap >= 0, |p_tok - z_i| >= R_i (Lemma E, token tilt free <= 1/64),
   |p - p'| >= 1 (tokens), token centres in their Fix boxes at V.
Optional XR rows ('xr'): each T interior-disjoint from the 28 Lemma XR rectangles (SAT gap), as in run 16.
Slack units: distances.  F* < 0 suggests the model is empty on the box; F* > 0 suggests a model point.
Method: penalty minimisation with projections, random restarts, margin continuation.  Tilts are sampled per
restart (endpoints and midpoints of the boxes), not optimised.
Usage: python3 disc_s1j_box.py A B RESTARTS SEED [xr]
"""
import math
import random
import sys

V = 11689 / 2500
S = 3937 / 4000
D = V - 4 * S
GAM = V - 4
EX, EY = 172481 / 64000, 147339 / 40000
H = {(0, 1), (1, 2)}
TOK = [(k, l) for k in range(4) for l in range(4) if (k, l) not in H]
M0 = 497689 / 1280000


def I(j):
    lo = M0 - 1 / 32 + j / 256
    return lo, lo + 1 / 256


def frame(m, sign=-1):
    c = (1 - m * m) / (1 + m * m)
    a = 2 * m / (1 + m * m)
    return c, sign * a


def fval(m):
    c, a = frame(m, 1)
    w = c + a
    return w - GAM * (w * w - 1)


def rlow(m):
    t = 2 * math.atan(m) - 1 / 64
    return (1 + math.cos(t) + math.sin(t)) / 2


def anchors(k):
    return k * S + D, (k + 1) * S


def xrects():
    out = []
    for axis in ('v', 'h'):
        for k in range(4):
            toks = [((k, l) if axis == 'v' else (l, k), anchors(l)) for l in range(4)
                    if ((k, l) if axis == 'v' else (l, k)) not in H]
            E = [0.0]
            for (_, (g, h)) in toks:
                E.append(max(E[-1] + 1, h))
            Sx = [V]
            for (_, (g, h)) in reversed(toks):
                Sx.append(min(Sx[-1] - 1, g))
            Sx = list(reversed(Sx))
            blo, bhi = anchors(k)
            for j in range(1, len(toks) + 1):
                lo, hi = Sx[j - 1], E[j]
                out.append(((blo, bhi), (lo, hi)) if axis == 'v' else ((lo, hi), (blo, bhi)))
    return out


XR = xrects()


def sq_normals(c, s):
    return [(c, s), (-s, c)]


def tt_gap(z0, f0, z1, f1):
    """SAT gap of two unit squares with frames f0, f1 (positive = separated); returns (gap, grad wrt z1)."""
    best, bn = -1e9, None
    for (c, s) in (f0, f1):
        for n in sq_normals(c, s):
            d = n[0] * (z1[0] - z0[0]) + n[1] * (z1[1] - z0[1])
            h0 = 0.5 * (abs(n[0] * f0[0] + n[1] * f0[1]) + abs(-n[0] * f0[1] + n[1] * f0[0]))
            h1 = 0.5 * (abs(n[0] * f1[0] + n[1] * f1[1]) + abs(-n[0] * f1[1] + n[1] * f1[0]))
            gap = abs(d) - h0 - h1
            if gap > best:
                best, bn = gap, (n[0] * (1 if d >= 0 else -1), n[1] * (1 if d >= 0 else -1))
    return best, bn


def rect_gap(z, f, rx, ry):
    """SAT gap between the unit square (centre z, frame f) and an axis rectangle; returns (gap, grad wrt z)."""
    best, bn = -1e9, None
    cx, cy = (rx[0] + rx[1]) / 2, (ry[0] + ry[1]) / 2
    hx, hy = (rx[1] - rx[0]) / 2, (ry[1] - ry[0]) / 2
    for n in [(1.0, 0.0), (0.0, 1.0)] + sq_normals(*f):
        d = n[0] * (z[0] - cx) + n[1] * (z[1] - cy)
        hs = 0.5 * (abs(n[0] * f[0] + n[1] * f[1]) + abs(-n[0] * f[1] + n[1] * f[0]))
        hr = abs(n[0]) * hx + abs(n[1]) * hy
        gap = abs(d) - hs - hr
        if gap > best:
            best, bn = gap, (n[0] * (1 if d >= 0 else -1), n[1] * (1 if d >= 0 else -1))
    return best, bn


def main():
    A, B, restarts, seed = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    use_xr = len(sys.argv) > 5 and sys.argv[5] == 'xr'
    rng = random.Random(seed)
    tb = [(max(k * S + S / 2, 0.5), min(k * S + D + S / 2, V - 0.5)) for k in range(4)]
    boxes = [(tb[k], tb[l]) for (k, l) in TOK]
    best = None
    for r in range(restarts):
        ms = [rng.choice([I(A)[0], sum(I(A)) / 2, I(A)[1]]), rng.choice([I(B)[0], sum(I(B)) / 2, I(B)[1]])]
        fr = [frame(m) for m in ms]
        R = [rlow(m) for m in ms]
        zb = []
        for m in ms:
            f = fval(m)
            zb.append(((S + f / 2, EX - f / 2), (2 * S + f / 2, EY - f / 2)))
        Z = [[rng.uniform(*zb[i][0]), rng.uniform(*zb[i][1])] for i in range(2)]
        P = [[rng.uniform(*bx), rng.uniform(*by)] for (bx, by) in boxes]

        def evaluate(Z, P, margin, grad):
            tot = 0.0
            GZ = [[0.0, 0.0], [0.0, 0.0]]
            GP = [[0.0, 0.0] for _ in P]
            mn = 1e9
            gap, n = tt_gap(Z[0], fr[0], Z[1], fr[1])
            mn = min(mn, gap)
            v = margin - gap
            if v > 0:
                tot += v * v
                GZ[1][0] -= 2 * v * n[0]; GZ[1][1] -= 2 * v * n[1]
                GZ[0][0] += 2 * v * n[0]; GZ[0][1] += 2 * v * n[1]
            if use_xr:
                for i in range(2):
                    for (rx, ry) in XR:
                        gap, n = rect_gap(Z[i], fr[i], rx, ry)
                        mn = min(mn, gap)
                        v = margin - gap
                        if v > 0:
                            tot += v * v
                            GZ[i][0] -= 2 * v * n[0]; GZ[i][1] -= 2 * v * n[1]
            for a in range(len(P)):
                for b in range(a + 1, len(P)):
                    dx, dy = P[a][0] - P[b][0], P[a][1] - P[b][1]
                    rr = math.hypot(dx, dy) + 1e-12
                    mn = min(mn, rr - 1)
                    v = 1 + margin - rr
                    if v > 0:
                        tot += v * v
                        GP[a][0] -= 2 * v * dx / rr; GP[a][1] -= 2 * v * dy / rr
                        GP[b][0] += 2 * v * dx / rr; GP[b][1] += 2 * v * dy / rr
                for i in range(2):
                    dx, dy = P[a][0] - Z[i][0], P[a][1] - Z[i][1]
                    rr = math.hypot(dx, dy) + 1e-12
                    mn = min(mn, rr - R[i])
                    v = R[i] + margin - rr
                    if v > 0:
                        tot += v * v
                        GP[a][0] -= 2 * v * dx / rr; GP[a][1] -= 2 * v * dy / rr
                        GZ[i][0] += 2 * v * dx / rr; GZ[i][1] += 2 * v * dy / rr
            return tot, mn, GZ, GP

        for margin in (0.03, 0.015, 0.008, 0.004, 0.002, 0.0):
            lr = 0.03
            for it in range(1500):
                tot, mn, GZ, GP = evaluate(Z, P, margin, True)
                if tot < 1e-16:
                    break
                for i in range(2):
                    Z[i][0] = min(max(Z[i][0] - lr * GZ[i][0], zb[i][0][0]), zb[i][0][1])
                    Z[i][1] = min(max(Z[i][1] - lr * GZ[i][1], zb[i][1][0]), zb[i][1][1])
                for a in range(len(P)):
                    (x0, x1), (y0, y1) = boxes[a]
                    P[a][0] = min(max(P[a][0] - lr * GP[a][0], x0), x1)
                    P[a][1] = min(max(P[a][1] - lr * GP[a][1], y0), y1)
        tot, mn, _, _ = evaluate(Z, P, 0.0, False)
        if best is None or mn > best[0]:
            best = (mn, ms, [tuple(z) for z in Z], [tuple(p) for p in P])
    mn, ms, Z, P = best
    print("DISCOVERY S1J%s box=(%d,%d) restarts=%d seed=%d  F*=%.6f" % ('+XR' if use_xr else '', A, B, restarts,
                                                                       seed, mn))
    print("  m=%s z0=(%.6f,%.6f) z1=(%.6f,%.6f)" % (['%.7f' % m for m in ms], Z[0][0], Z[0][1], Z[1][0], Z[1][1]))
    print("  tokens " + " ".join("%s:(%.4f,%.4f)" % (t, p[0], p[1]) for t, p in zip(TOK, P)))


if __name__ == '__main__':
    main()
