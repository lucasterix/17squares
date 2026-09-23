"""DISCOVERY ONLY (floats): direct point search in the dense2 system for LARGE m (few A squares),
where pattern enumeration is too expensive.  Variables: centres of the m T squares (P1..P3 first);
J-sets are DERIVED (lines within lRin; lines in [lRout, lRin) may be counted either way, we take
them in J); A squares: a pair vector a is optimised greedily after each move.
Slack = min over: walls, pins, chain gaps >= b, J validity, line budgets, midpoint probes, dense
probes (all with the point versions of the certificate's lower bounds, phase decoupled).
usage: python point_dense2_float.py M SEED ITERS"""
import sys, math, random
import refined_m6_float as RF
import refined_gap_float as G
import refined_dense2_float as D2
C = D2.RS.C

V = RF.V; H = RF.H; R = RF.R
NL = 8
VALID = set(C.INTS)


def gpt(x, s):
    """point lower bound of a T chord at s (decoupled over nothing: s fixed)."""
    W = min(RF.wb, 2 * x, 2 * (V - x))
    u = abs(x - s)
    if u >= 0.5:
        return 0.0
    return min(1.0, max(0.0, (W - 2 * u) / (W * W - 1)))


def glin(x, L):
    llo, lhi = RF.LINT[L]
    W = min(RF.wb, 2 * x, 2 * (V - x))
    u = max(abs(x - llo), abs(x - lhi))
    if u >= 0.5:
        return 0.0
    return min(1.0, max(0.0, (W - 2 * u) / (W * W - 1)))


def evaluate(xs, nA_total):
    sl = []
    Js = []
    for i, x in enumerate(xs):
        sl.append(x - RF.wd / 2); sl.append(V - RF.wd / 2 - x)
        J = tuple(L for L in range(NL) if min(abs(x - RF.LINT[L][0]), abs(x - RF.LINT[L][1])) < RF.lRin)
        Js.append(set(J))
        sl.append(0.0 if J in VALID else -0.05)
    for k in range(3):
        sl.append(xs[k] - RF.Pm[k]); sl.append(RF.Pp[k] - xs[k])
        need = C.PIN_R[['P1', 'P2', 'P3'][k]]
        sl.append(0.0 if need <= Js[k] else -0.05)
    sl.append(xs[1] - xs[0] - RF.b); sl.append(xs[2] - xs[1] - RF.b)
    # T loads
    lineT = []
    for L in range(NL):
        tot = 0.0
        for i, (x, J) in enumerate(zip(xs, Js)):
            v = max(glin(x, L), R if L in J else 0.0)
            if i < 3 and L in C.PIN_H[['P1', 'P2', 'P3'][i]]:
                v = max(v, H)          # pinned H-chords (used by the capacity count)
            tot += v
        lineT.append(tot)
    gapT = []
    for k in range(7):
        best = 0.0
        for idx in D2.PIDX[k]:
            s = RF.LINT[idx][0]
            tot = sum(max(gpt(x, s), R if (k in J and k + 1 in J) else 0.0) for x, J in zip(xs, Js))
            best = max(best, tot)
        gapT.append(best)
    mids = []
    for (i1, i2) in ((0, 1), (1, 2)):
        mu = (xs[i1] + xs[i2]) / 2
        k = G.gap_of(mu, mu)
        if k is not None:
            mids.append((k, 2 * RF.g(RF.wb, (xs[i2] - xs[i1]) / 2) +
                         sum(gpt(x, mu) for j, x in enumerate(xs) if j not in (i1, i2))))
    # greedy A placement: maximise the number of A squares that fit (pair vector)
    a = [0] * 7
    def fits(a):
        nA = [0] * 8
        for j, v in enumerate(a):
            nA[j] += v; nA[j + 1] += v
        m1 = min(V - H * nA[L] - lineT[L] for L in range(NL))
        m2 = min(V - H * a[j] - gapT[j] for j in range(7))
        m3 = min([V - H * a[j] - ld for j, ld in mids] or [9.0])
        return min(m1, m2, m3)
    placed = 0
    while placed < nA_total:
        best = None
        for k in range(7):
            a[k] += 1
            f = fits(a)
            if best is None or f > best[0]:
                best = (f, k)
            a[k] -= 1
        a[best[1]] += 1; placed += 1
    sl.append(fits(a))
    return min(sl), a, Js


def search(m, seed, iters):
    rng = random.Random(seed)
    nA = 17 - m
    xs = [rng.uniform(RF.Pm[k], RF.Pp[k]) for k in range(3)] + \
         [rng.uniform(0.55, V - 0.55) for _ in range(m - 3)]
    cur, a, Js = evaluate(xs, nA)
    for it in range(iters):
        i = rng.randrange(m)
        sig = 0.3 * (1 - it / iters) + 1e-4
        old = xs[i]
        xs[i] = min(V - RF.wd / 2, max(RF.wd / 2, xs[i] + rng.gauss(0, sig)))
        v, a2, J2 = evaluate(xs, nA)
        if v >= cur:
            cur, a, Js = v, a2, J2
        else:
            xs[i] = old
    return cur, xs, a, Js


if __name__ == '__main__':
    m, seed, iters = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    best, xs, a, Js = search(m, seed, iters)
    print('m', m, 'seed', seed, 'best min slack %.5f' % best, 'a', a)
    print(sorted(('%.4f' % x, ''.join(C.NAMES[L][0] + C.NAMES[L][1] for L in sorted(J))) for x, J in zip(xs, Js)))
