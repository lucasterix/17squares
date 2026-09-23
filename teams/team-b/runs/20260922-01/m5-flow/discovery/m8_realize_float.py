"""DISCOVERY ONLY (floats): search a 1D realisation with m = 8 tilted squares (row F1) of the
vertical-line chord-load relaxation (VLR):
  * 17 squares (tilt t_i, first-coordinate centre x_i); 8 with delta < t <= beta, 9 with t <= delta;
  * walls  w_i/2 <= x_i <= V - w_i/2;
  * chain E1 < P1 < P2 < P3 < E5 with x-gaps >= (1/w_a + 1/w_b)/2 (disjoint inscribed boxes);
  * load(s) = sum_i chord_i(s) <= V for EVERY vertical line s (checked at all breakpoints).
Initial layout from the undecided m=8 refined-system boxes (discovery/refined_gap_m8.log).
usage: python m8_realize_float.py SEED ITERS INIT"""
import math, random, json, sys

V = 4.6756
BETA = math.radians(8.28); DELTA = 1 / 64


def w(t):
    return math.cos(t) + math.sin(t)


def chord(t, u):
    u = abs(u)
    if t <= 0:
        return 1.0 if u < 0.5 else 0.0
    c, s = math.cos(t), math.sin(t); ww = c + s
    if u >= ww / 2:
        return 0.0
    return min(1 / c, (ww / 2 - u) / (c * s))


def breakpoints(t, x):
    if t <= 0:
        return (x - 0.5, x + 0.5)
    c, s = math.cos(t), math.sin(t)
    return (x - (c + s) / 2, x - (c - s) / 2, x + (c - s) / 2, x + (c + s) / 2)


def load_profile(sq):
    pts = set()
    for (_, t, x) in sq.values():
        pts.update(breakpoints(t, x))
    best = (-1.0, None)
    for p in pts:
        for e in (-1e-12, 1e-12):
            s_ = p + e
            if 0 < s_ < V:
                L = sum(chord(t, x - s_) for (_, t, x) in sq.values())
                if L > best[0]:
                    best = (L, s_)
    return best


CHAIN = ['E1', 'P1', 'P2', 'P3', 'E5']


def slacks(sq):
    out = []
    for nm, (tp, t, x) in sq.items():
        ww = 1.0 if t <= 0 else w(t)
        out.append(x - ww / 2); out.append(V - ww / 2 - x)
        if tp == 'T':
            out.append(10 * (t - DELTA)); out.append(10 * (BETA - t))
        else:
            out.append(10 * (DELTA - t))
    for a, b in zip(CHAIN, CHAIN[1:]):
        ta, tb = sq[a][1], sq[b][1]
        ha = 1 / (1.0 if ta <= 0 else w(ta)); hb = 1 / (1.0 if tb <= 0 else w(tb))
        out.append(sq[b][2] - sq[a][2] - (ha + hb) / 2)
    out.append(V - load_profile(sq)[0])
    return out


INITS = {
    # pattern 1 of the log: extras {q0,r3}x4, {q3,r0}; a = (0,0,3,0,3,0,3)
    'p1': {'P1': ('T', BETA, 1.448), 'P2': ('T', BETA, 2.330), 'P3': ('T', BETA, 3.212),
           'X1': ('T', BETA, 1.147), 'X2': ('T', math.radians(6), 0.555), 'X3': ('T', BETA, 1.174),
           'X4': ('T', math.radians(6), 0.568), 'E5': ('T', math.radians(6), 4.155),
           'E1': ('A', 0.0, 0.5), 'A1': ('A', 0.0, 1.87), 'A2': ('A', 0.0, 1.87), 'A3': ('A', 0.0, 1.87),
           'A4': ('A', 0.0, 2.80), 'A5': ('A', 0.0, 2.80), 'A6': ('A', 0.0, 2.80),
           'A7': ('A', 0.0, 3.74), 'A8': ('A', 0.0, 3.74)},
}


def all_constraints(sq):
    """individual slacks incl. load at every breakpoint (for a smooth penalty)."""
    out = slacks_nolfull(sq)
    pts = set()
    for (_, t, x) in sq.values():
        pts.update(breakpoints(t, x))
    for p in pts:
        for e in (-1e-12, 1e-12):
            s_ = p + e
            if 0 < s_ < V:
                out.append(V - sum(chord(t, x - s_) for (_, t, x) in sq.values()))
    return out


def slacks_nolfull(sq):
    return slacks(sq)[:-1]


def penalty(sq, margin):
    return sum((margin - v) ** 2 for v in all_constraints(sq) if v < margin)


def search_pen(sq, seed, iters, margin=0.02):
    rng = random.Random(seed)
    cur = penalty(sq, margin)
    names = list(sq)
    for it in range(iters):
        nm = rng.choice(names)
        tp, t, x = sq[nm]
        sig = 0.03 * (1 - it / iters) + 1e-5
        nt = t
        if rng.random() < 0.4:
            if tp == 'T':
                nt = min(BETA, max(DELTA + 1e-9, t + rng.gauss(0, sig / 4)))
            else:
                nt = min(DELTA, max(0.0, t + rng.gauss(0, sig / 4)))
        nx = x + rng.gauss(0, sig)
        old = sq[nm]; sq[nm] = (tp, nt, nx)
        v = penalty(sq, margin)
        if v <= cur:
            cur = v
        else:
            sq[nm] = old
    return cur, sq


def search(sq, seed, iters):
    rng = random.Random(seed)
    cur = min(slacks(sq))
    names = list(sq)
    for it in range(iters):
        nm = rng.choice(names)
        tp, t, x = sq[nm]
        sig = 0.02 * (1 - it / iters) + 1e-5
        nt = t
        if rng.random() < 0.4:
            if tp == 'T':
                nt = min(BETA, max(DELTA + 1e-9, t + rng.gauss(0, sig / 4)))
            else:
                nt = min(DELTA, max(0.0, t + rng.gauss(0, sig / 4)))
        nx = x + rng.gauss(0, sig)
        old = sq[nm]; sq[nm] = (tp, nt, nx)
        v = min(slacks(sq))
        if v >= cur:
            cur = v
        else:
            sq[nm] = old
    return cur, sq


if __name__ == '__main__':
    seed = int(sys.argv[1]); iters = int(sys.argv[2]); init = sys.argv[3]
    sq = dict(INITS[init])
    pen, sq = search_pen(sq, seed, iters)
    print('penalty', pen, 'min slack', min(slacks(sq)))
    best, sq = search(sq, seed + 1, iters // 3)
    print('min slack', best)
    for nm in sorted(sq, key=lambda k: sq[k][2]):
        tp, t, x = sq[nm]
        print('%3s %s tilt %.5f deg x %.6f' % (nm, tp, math.degrees(t), x))
    print('max load over all vertical lines: %.6f at %.4f (V=%.4f)' % (*load_profile(sq), V))
    json.dump({k: list(v) for k, v in sq.items()}, open('m8_realization_float_%s_%d.json' % (init, seed), 'w'), indent=1)
