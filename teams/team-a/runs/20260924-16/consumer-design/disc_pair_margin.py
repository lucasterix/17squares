"""disc_pair_margin.py -- DISCOVERY ONLY (floats; not evidence).  Team A run 20260924-16, consumer-design.

For the si12 pair type (0102,0102;-,-) on the tilt box I_a x I_b of the atc-pilot grid, estimate
    F* = max over (m0 in I_a, m1 in I_b, centres) of min(all margins)
for four obstacle models of the tokens (both T squares: typing box of their own tilt, container [0,V]^2,
T-T separation):
  XR    : the 28 cross rectangles of Lemma XR (continuum ATC(a) on every band line; fixed obstacles);
  L328  : ATC(a) slot rows on the 328 pilot lines only (the stopped pilot's line set);
  ANCH  : anchor squares G_k x G_l (side 4913/20000), the natural fixed inner squares of Fix tokens;
  HMAX  : boxes H*_k x H*_l (geom_cd.hstar; sides 1307/5000 or 10771/40000 at walls), which CONTAIN every
          inner body of a Fix token (Fix ranges + container).
  INN   : SOUND inner octagons of the 14 Fix tokens (geom_cd.token_inner_facets; OCT over |tau|<=2atan(1/127)
          shrunk by the Fix centre box clipped to the container); the brief's literal inner-obstacle model.
  XRI   : XR together with INN (sound).
  XRH   : XR together with HMAX (an UPPER bound on what any Fix-token inner body can add to XR; HMAX itself
          is not a valid obstacle, so XRH is not a sound model, only a bound on possible gain).
A margin is a signed separation gap (positive = separated / satisfied).  F* < 0 suggests the model is empty on
the box; F* > 0 suggests a feasible point (then an exact rational check is required, see witness_check.py).
Objective 'tt' (7th argument) instead maximises the T-T separation margin subject to both squares being
individually feasible (single rows penalised x1000): it measures how robustly feasible singles overlap.
Pattern search with deterministic random restarts.  Usage:
  /opt/homebrew/bin/python3 disc_pair_margin.py MODEL A B [RESTARTS] [SEED] [min|tt]
"""
import math
import random
import sys
from fractions import Fraction as Fr

import geom_cd as g

Vf, Sf, Df, GAMf = float(g.V), float(g.S), float(g.D), float(g.GAM)
EXf, EYf = float(g.EX), float(g.EY)


def frame_f(m, sign=-1):
    c = (1 - m * m) / (1 + m * m)
    a = 2 * m / (1 + m * m)
    return c, sign * a


def fval_f(m):
    c, a = frame_f(m, 1)
    w = c + a
    return w - GAMf * (w * w - 1)


def sq_poly(x, y, c, s):
    return [(x + c * a - s * b, y + s * a + c * b) for a, b in ((.5, .5), (-.5, .5), (-.5, -.5), (.5, -.5))]


def sep(P, Q, axes):
    best = -1e9
    for (nx, ny) in axes:
        pa = [nx * x + ny * y for (x, y) in P]
        qa = [nx * x + ny * y for (x, y) in Q]
        gap = max(min(qa) - max(pa), min(pa) - max(qa))
        if gap > best:
            best = gap
    return best


AX = [(1.0, 0.0), (0.0, 1.0)]


def build(model):
    obs = []
    if model in ('XR', 'XRH', 'XRI'):
        for (_, _, rx, ry) in g.xrects(g.H_SI12):
            obs.append([(float(rx[0]), float(ry[0])), (float(rx[1]), float(ry[0])),
                        (float(rx[1]), float(ry[1])), (float(rx[0]), float(ry[1]))])
    if model in ('ANCH', 'HMAX', 'XRH'):
        for k in range(4):
            for l in range(4):
                if (k, l) in g.H_SI12:
                    continue
                if model == 'ANCH':
                    (x0, x1), (y0, y1) = g.anchors(k), g.anchors(l)
                else:
                    (x0, x1), (y0, y1) = g.hstar(k), g.hstar(l)
                x0, x1, y0, y1 = float(x0), float(x1), float(y0), float(y1)
                obs.append([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    if model in ('INN', 'XRI'):
        for k in range(4):
            for l in range(4):
                if (k, l) in g.H_SI12:
                    continue
                P = g.facets_to_poly(g.token_inner_facets(k, l))
                obs.append([(float(x), float(y)) for (x, y) in P])
    lines = []
    if model == 'L328':
        for axis in ('v', 'h'):
            for k in range(4):
                gl, _, _ = g.band_gaps(g.H_SI12, axis, k)
                lo, hi = g.anchors(k)
                ts = [lo + (hi - lo) * Fr(r, 40) for r in range(1, 40)]
                ts += [lo + (hi - lo) / 10 ** 6, hi - (hi - lo) / 10 ** 6]
                for t in ts:
                    lines.append((axis, float(t), [(float(a), float(b)) for (_, _, (a, b)) in gl]))
    return obs, lines


def chord_f(P, axis, t):
    pts = []
    n = len(P)
    for i in range(n):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % n]
        a1, b1 = (x1, y1) if axis == 'v' else (y1, x1)
        a2, b2 = (x2, y2) if axis == 'v' else (y2, x2)
        if (a1 - t) * (a2 - t) > 0 or a1 == a2:
            continue
        lam = (t - a1) / (a2 - a1)
        pts.append(b1 + lam * (b2 - b1))
    return (min(pts), max(pts)) if pts else None


def margins(v, a, b, obs, lines):
    m0 = min(max(v[0], a[0]), a[1])
    m1 = min(max(v[1], b[0]), b[1])
    out = []
    polys = []
    for (m, x, y) in ((m0, v[2], v[3]), (m1, v[4], v[5])):
        c, s = frame_f(m)
        f = fval_f(m)
        out.append(('typ', min(x - (Sf + f / 2), EXf - f / 2 - x, y - (2 * Sf + f / 2), EYf - f / 2 - y)))
        P = sq_poly(x, y, c, s)
        out.append(('box', min(min(p[0] for p in P), min(p[1] for p in P), Vf - max(p[0] for p in P),
                               Vf - max(p[1] for p in P))))
        axes = [(c, s), (-s, c)] + AX
        for j, O in enumerate(obs):
            ax2 = axes if len(O) == 4 else axes + ONORM[j]
            out.append(('obs%d' % j, sep(P, O, ax2)))
        for (axis, t, gaps) in lines:
            coords = [p[0] if axis == 'v' else p[1] for p in P]
            if t <= min(coords) or t >= max(coords):
                continue
            ch = chord_f(P, axis, t)
            for (lo, hi) in gaps:
                out.append(('line', max(lo - ch[1], ch[0] - hi)))
        polys.append((P, (c, s)))
    (P0, (c0, s0)), (P1, (c1, s1)) = polys
    out.append(('TT', sep(P0, P1, [(c0, s0), (-s0, c0), (c1, s1), (-s1, c1)])))
    return out


ONORM = {}


def set_normals(obs):
    ONORM.clear()
    for j, O in enumerate(obs):
        nn = []
        for i in range(len(O)):
            (x1, y1), (x2, y2) = O[i], O[(i + 1) % len(O)]
            dx, dy = x2 - x1, y2 - y1
            ln = (dx * dx + dy * dy) ** 0.5
            nn.append((dy / ln, -dx / ln))
        ONORM[j] = nn


OBJ = {'mode': 'min'}


def F(v, a, b, obs, lines):
    ms = margins(v, a, b, obs, lines)
    if OBJ['mode'] == 'min':
        return min(x for (_, x) in ms)
    # 'tt': best T-T separation among pairs of individually feasible squares (penalised single rows)
    tt = [x for (k, x) in ms if k == 'TT'][0]
    single = min(x for (k, x) in ms if k != 'TT')
    return min(tt, 1000 * single)


def search(model, ia, ib, restarts, seed):
    a = tuple(float(x) for x in g.I(ia))
    b = tuple(float(x) for x in g.I(ib))
    obs, lines = build(model)
    set_normals(obs)
    Z = [float(x) for x in g.zbox_0102(*g.I(max(ia, ib)))[0] + g.zbox_0102(*g.I(max(ia, ib)))[1]]
    rnd = random.Random(seed)
    best = (-1e9, None)
    for r in range(restarts):
        v = [rnd.uniform(*a), rnd.uniform(*b), rnd.uniform(Z[0], Z[1]), rnd.uniform(Z[2], Z[3]),
             rnd.uniform(Z[0], Z[1]), rnd.uniform(Z[2], Z[3])]
        fv = F(v, a, b, obs, lines)
        step = [(a[1] - a[0]) / 2, (b[1] - b[0]) / 2, .1, .1, .1, .1]
        while max(step[2:]) > 1e-7:
            improved = False
            for i in range(6):
                for sgn in (1, -1):
                    w = list(v)
                    w[i] += sgn * step[i]
                    fw = F(w, a, b, obs, lines)
                    if fw > fv:
                        v, fv, improved = w, fw, True
            if not improved:
                step = [s_ / 2 for s_ in step]
        if fv > best[0]:
            best = (fv, v)
    fv, v = best
    ms = margins(v, a, b, obs, lines)
    ms.sort(key=lambda t: t[1])
    return fv, v, ms[:6]


def main():
    model, ia, ib = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    restarts = int(sys.argv[4]) if len(sys.argv) > 4 else 60
    seed = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    if len(sys.argv) > 6:
        OBJ['mode'] = sys.argv[6]
    fv, v, worst = search(model, ia, ib, restarts, seed)
    a = tuple(float(x) for x in g.I(ia))
    b = tuple(float(x) for x in g.I(ib))
    v = [min(max(v[0], a[0]), a[1]), min(max(v[1], b[0]), b[1])] + list(v[2:])
    print("DISCOVERY model=%s box=(%d,%d) restarts=%d seed=%d objective=%s  F*=%.6f" % (
        model, ia, ib, restarts, seed, OBJ['mode'], fv))
    print("  pose (m clamped to the box) m0=%.9f m1=%.9f z0=(%.6f,%.6f) z1=(%.6f,%.6f)" % tuple(v))
    print("  binding:", ", ".join("%s=%.6f" % t for t in worst))


if __name__ == "__main__":
    main()
