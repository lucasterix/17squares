"""DISCOVERY ONLY (floats). 1D chord-density relaxation along one axis.

Squares: tilt t_i in [0, pi/4], centre p_i in [w_i/2, L - w_i/2].
F(x) = sum_i chord_i(x).  Relaxation P1D: F(x) <= L for all x.
Narrow squares: width <= W (tilt <= tW).  Wide: width > W.
Optionally a five-chain along the axis (boxes of side 1/w disjoint in order).
We minimise max_x F(x) - L by simulated annealing.  Nothing here is a proof.
"""
import math, random, sys, json

V = 11689/2500
W = 2289/2000
tW = math.asin(W/math.sqrt(2)) - math.pi/4


def prof(t):
    c, s = math.cos(t), math.sin(t)
    return c, s


def chord(x, p, t):
    c, s = math.cos(t), math.sin(t)
    d = abs(x - p)
    if d <= (c - s)/2:
        return 1/c
    if d < (c + s)/2:
        return ((c + s)/2 - d)/(c*s)
    return 0.0


def maxF(P, T, L):
    pts = []
    for p, t in zip(P, T):
        c, s = math.cos(t), math.sin(t)
        for a in ((c - s)/2, (c + s)/2):
            pts += [p - a, p + a]
    best = -1; arg = None
    for x in pts:
        if x < 0 or x > L:
            continue
        v = sum(chord(x, p, t) for p, t in zip(P, T))
        if v > best:
            best, arg = v, x
    return best, arg


def excess(P, T, L, lev):
    pts = []
    for p, t in zip(P, T):
        c, s = math.cos(t), math.sin(t)
        for a in ((c - s)/2, (c + s)/2):
            pts += [p - a, p + a]
    tot = 0; mx = -1
    for x in pts:
        v = sum(chord(x, p, t) for p, t in zip(P, T))
        mx = max(mx, v)
        if v > lev:
            tot += v - lev
    return mx, tot


def chain_pen(P, T, chain):
    if not chain:
        return 0.0
    pen = 0.0
    for a, b in zip(chain, chain[1:]):
        wa = math.cos(T[a]) + math.sin(T[a]); wb = math.cos(T[b]) + math.sin(T[b])
        need = (1/wa + 1/wb)/2
        if P[b] - P[a] < need:
            pen += need - (P[b] - P[a])
    return pen


def run(nnarrow, nwide, L, steps, seed, chain=None, widetilt=None):
    rnd = random.Random(seed)
    n = nnarrow + nwide
    T = [rnd.uniform(0.01, tW) for _ in range(nnarrow)] + \
        [widetilt if widetilt is not None else math.pi/4 - 1e-3 for _ in range(nwide)]
    P = []
    for i in range(n):
        w = math.cos(T[i]) + math.sin(T[i])
        P.append(rnd.uniform(w/2, L - w/2))
    if chain:
        # place chain in order
        xs = sorted(P[i] for i in chain)
        for i, x in zip(chain, xs):
            P[i] = x

    def obj(P, T):
        mx, tot = excess(P, T, L, L - 0.05)
        return mx + 0.2*tot + 10*chain_pen(P, T, chain)

    cur = obj(P, T); best = (cur, P[:], T[:])
    temp = 0.05
    for k in range(steps):
        i = rnd.randrange(n)
        P2, T2 = P[:], T[:]
        if rnd.random() < 0.7 or (i >= nnarrow and widetilt is not None):
            P2[i] += rnd.gauss(0, 0.05)
        else:
            if i < nnarrow:
                T2[i] = min(tW, max(1e-4, T2[i] + rnd.gauss(0, 0.01)))
            else:
                T2[i] = min(math.pi/4, max(tW + 1e-4, T2[i] + rnd.gauss(0, 0.02)))
        w = math.cos(T2[i]) + math.sin(T2[i])
        P2[i] = min(L - w/2, max(w/2, P2[i]))
        o = obj(P2, T2)
        if o < cur or rnd.random() < math.exp(-(o - cur)/temp):
            P, T, cur = P2, T2, o
            if cur < best[0]:
                best = (cur, P[:], T[:])
        temp = 0.05*(1 - k/steps) + 1e-5
    return best


if __name__ == '__main__':
    nn, nw, steps, seed = map(int, sys.argv[1:5])
    import os
    L = float(os.environ.get('LSIDE', V))
    chain = None
    if len(sys.argv) > 5:
        chain = [int(v) for v in sys.argv[5].split(',')]
    b = run(nn, nw, L, steps, seed, chain)
    mx, arg = maxF(b[1], b[2], L)
    print('narrow', nn, 'wide', nw, 'seed', seed, 'maxF', round(mx, 5), 'L', L,
          'slack', round(L - mx, 5), 'chainpen', chain_pen(b[1], b[2], chain))
    if os.environ.get('DUMP'):
        json.dump({'L': L, 'P': b[1], 'T': b[2], 'chain': chain, 'nnarrow': nn},
                  open(os.environ['DUMP'], 'w'), indent=1)
    order = sorted(range(len(b[1])), key=lambda i: b[1][i])
    for i in order:
        t = b[2][i]
        print(i, round(b[1][i], 4), round(math.degrees(t), 3), round(math.cos(t)+math.sin(t), 4))
