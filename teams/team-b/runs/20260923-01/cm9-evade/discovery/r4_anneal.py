"""DISCOVERY ONLY (floats).  General 2D relaxation R4:
  containment, pairwise interior-disjoint inscribed boxes (side 1/w), a five-chain
  along x (given indices), sum of interior chords <= L on EVERY vertical and EVERY
  horizontal line.  Square-square overlaps are NOT forbidden.
Start from a 1D x-solution (json from p1d_anneal/continuation) and a y-assignment.
Nothing here is a proof.
"""
import math, random, sys, json
from p1d_anneal import chord, tW, V


def wof(t):
    return math.cos(t) + math.sin(t)


def excess(P, T, lev):
    pts = []
    for p, tt in zip(P, T):
        c, s = math.cos(tt), math.sin(tt)
        for a in ((c - s)/2, (c + s)/2):
            pts += [p - a, p + a]
    mx = -1; tot = 0
    for x in pts:
        v = sum(chord(x, p, tt) for p, tt in zip(P, T))
        mx = max(mx, v); tot += max(0, v - lev)
    return mx, tot


def boxpen(X, Y, T):
    n = len(X); pen = 0
    for a in range(n):
        ha = 0.5/wof(T[a])
        for b in range(a):
            hb = 0.5/wof(T[b])
            ox = ha + hb - abs(X[a] - X[b]); oy = ha + hb - abs(Y[a] - Y[b])
            if ox > 0 and oy > 0:
                pen += min(ox, oy)
    return pen


def chainpen(X, T, chain):
    pen = 0
    for a, b in zip(chain, chain[1:]):
        need = (1/wof(T[a]) + 1/wof(T[b]))/2
        pen += max(0, need - (X[b] - X[a]))
    return pen


def contain(X, T, L):
    return sum(max(0, wof(t)/2 - p) + max(0, p - L + wof(t)/2) for p, t in zip(X, T))


def total(X, Y, T, L, chain, lev):
    mx, tx = excess(X, T, lev); my, ty = excess(Y, T, lev)
    return (max(mx, my) + 0.3*(tx + ty) + 30*chainpen(X, T, chain) + 30*(contain(X, T, L) + contain(Y, T, L))
            + 30*boxpen(X, Y, T)), mx, my


def anneal(X, Y, T, L, chain, nnarrow, steps, rnd, temp0=0.01, sig=0.02, fixT=False):
    lev = L - 0.02
    cur = total(X, Y, T, L, chain, lev)[0]; best = (cur, X[:], Y[:], T[:])
    n = len(X)
    for k in range(steps):
        temp = temp0*(1 - k/steps) + 1e-6
        i = rnd.randrange(n); X2, Y2, T2 = X[:], Y[:], T[:]
        u = rnd.random()
        if u < 0.08:
            j = rnd.randrange(n); Y2[i], Y2[j] = Y2[j], Y2[i]
        elif u < 0.35:
            X2[i] += rnd.gauss(0, sig)
        elif u < 0.8 or fixT:
            Y2[i] += rnd.gauss(0, sig)
        elif i < nnarrow:
            T2[i] = min(tW, max(1e-4, T2[i] + rnd.gauss(0, sig/2)))
        else:
            T2[i] = min(math.pi/4, max(tW + 1e-4, T2[i] + rnd.gauss(0, sig)))
        o = total(X2, Y2, T2, L, chain, lev)[0]
        if o < cur or rnd.random() < math.exp(-(o - cur)/temp):
            X, Y, T, cur = X2, Y2, T2, o
            if cur < best[0]:
                best = (cur, X[:], Y[:], T[:])
    return best


if __name__ == '__main__':
    src = json.load(open(sys.argv[1]))
    if isinstance(src, list):
        src = src[-1]
    X, T, L = src['P'], src['T'], src['L']
    chain = src['chain']; nnarrow = src['nnarrow']
    seed = int(sys.argv[2]); out = sys.argv[3]; rounds = int(sys.argv[4]) if len(sys.argv) > 4 else 6
    rnd = random.Random(seed)
    # initial y: greedy rows -- sort by x, assign round-robin rows, then y = row pattern
    order = sorted(range(len(X)), key=lambda i: X[i])
    rowpos = [0.58, 1.6, 2.9, 4.05]
    Y = [0.0]*len(X)
    for k, i in enumerate(order):
        Y[i] = rowpos[(k + seed) % 4]*L/V + rnd.gauss(0, 0.05)
    for r in range(rounds):
        b = anneal(X, Y, T, L, chain, nnarrow, 8000, rnd, temp0=0.02 if r < 2 else 0.005,
                   sig=0.05 if r < 2 else 0.015)
        _, X, Y, T = b
        o, mx, my = total(X, Y, T, L, chain, L - 0.02)
        print('round', r, 'maxFx', round(mx, 5), 'maxFy', round(my, 5), 'box', round(boxpen(X, Y, T), 6),
              'chain', round(chainpen(X, T, chain), 6), 'cont', round(contain(X, T, L) + contain(Y, T, L), 6), flush=True)
    json.dump({'L': L, 'X': X, 'Y': Y, 'T': T, 'chain': chain, 'nnarrow': nnarrow}, open(out, 'w'), indent=1)
