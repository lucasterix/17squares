"""disc_single_margin.py -- DISCOVERY ONLY (floats; not evidence).  Team A run 20260924-16, consumer-design.

Single T square of cell 0102, sign -1, tilt m in I_j: estimate max over (m, centre) of min(margins) against
typing, container and the token model (XR, L328, ANCH, HMAX as in disc_pair_margin.py).  No T-T row.
Usage: /opt/homebrew/bin/python3 disc_single_margin.py MODEL J [RESTARTS] [SEED]
"""
import random
import sys

import disc_pair_margin as dp
import geom_cd as g


def margins1(v, a, obs, lines):
    m = min(max(v[0], a[0]), a[1])
    x, y = v[1], v[2]
    c, s = dp.frame_f(m)
    f = dp.fval_f(m)
    out = [('typ', min(x - (dp.Sf + f / 2), dp.EXf - f / 2 - x, y - (2 * dp.Sf + f / 2), dp.EYf - f / 2 - y))]
    P = dp.sq_poly(x, y, c, s)
    out.append(('box', min(min(p[0] for p in P), min(p[1] for p in P), dp.Vf - max(p[0] for p in P),
                           dp.Vf - max(p[1] for p in P))))
    axes = [(c, s), (-s, c)] + dp.AX
    for j, O in enumerate(obs):
        out.append(('obs%d' % j, dp.sep(P, O, axes)))
    for (axis, t, gaps) in lines:
        coords = [p[0] if axis == 'v' else p[1] for p in P]
        if t <= min(coords) or t >= max(coords):
            continue
        ch = dp.chord_f(P, axis, t)
        for (lo, hi) in gaps:
            out.append(('line@%s%.5f' % (axis, t), max(lo - ch[1], ch[0] - hi)))
    return out


def main():
    model, j = sys.argv[1], int(sys.argv[2])
    restarts = int(sys.argv[3]) if len(sys.argv) > 3 else 100
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    a = tuple(float(x) for x in g.I(j))
    obs, lines = dp.build(model)
    Zx, Zy = g.zbox_0102(*g.I(j))
    Z = [float(Zx[0]), float(Zx[1]), float(Zy[0]), float(Zy[1])]
    rnd = random.Random(seed)
    best = (-1e9, None)
    sols = []
    for r in range(restarts):
        v = [rnd.uniform(*a), rnd.uniform(Z[0], Z[1]), rnd.uniform(Z[2], Z[3])]
        fv = min(t for (_, t) in margins1(v, a, obs, lines))
        step = [(a[1] - a[0]) / 2, .1, .1]
        while max(step[1:]) > 1e-8:
            imp = False
            for i in range(3):
                for sg in (1, -1):
                    w = list(v)
                    w[i] += sg * step[i]
                    fw = min(t for (_, t) in margins1(w, a, obs, lines))
                    if fw > fv:
                        v, fv, imp = w, fw, True
            if not imp:
                step = [x / 2 for x in step]
        v[0] = min(max(v[0], a[0]), a[1])
        sols.append((fv, v))
        if fv > best[0]:
            best = (fv, v)
    fv, v = best
    ms = sorted(margins1(v, a, obs, lines), key=lambda t: t[1])[:5]
    feas = [s_ for s_ in sols if s_[0] > 0]
    print("DISCOVERY single model=%s I_%d restarts=%d seed=%d  best=%.6f  (#restarts ending feasible: %d)" % (
        model, j, restarts, seed, fv, len(feas)))
    print("  pose m=%.9f z=(%.6f,%.6f)" % tuple(v))
    print("  binding:", ", ".join("%s=%.6f" % t for t in ms))
    # distinct local optima (rounded centres) for a picture of the feasible components
    seen = {}
    for (f_, w) in sols:
        key = (round(w[1], 2), round(w[2], 2))
        if key not in seen or seen[key][0] < f_:
            seen[key] = (f_, w)
    tops = sorted(seen.values(), key=lambda t: -t[0])[:8]
    for (f_, w) in tops:
        print("   local opt %.6f at m=%.6f z=(%.4f,%.4f)" % (f_, w[0], w[1], w[2]))


if __name__ == "__main__":
    main()
