"""DISCOVERY ONLY (floats).  Continuation in L for the 1D chain relaxation.

Start from a feasible configuration at L0, shrink L step by step (scaling centres
towards the middle), re-anneal locally.  Saves the best configuration per L to
json.  Nothing here is a proof.
"""
import math, random, sys, json
from p1d_anneal import chord, tW, V, chain_pen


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


def contain(P, T, L):
    return sum(max(0, wof(t)/2 - p) + max(0, p - L + wof(t)/2) for p, t in zip(P, T))


def anneal(P, T, L, chain, nnarrow, steps, rnd, temp0=0.01, sig=0.02):
    def obj(P, T):
        mx, tot = excess(P, T, L - 0.02)
        return mx + 0.3*tot + 30*chain_pen(P, T, chain) + 30*contain(P, T, L)
    cur = obj(P, T); best = (cur, P[:], T[:])
    n = len(P)
    for k in range(steps):
        temp = temp0*(1 - k/steps) + 1e-6
        i = rnd.randrange(n); P2, T2 = P[:], T[:]
        if rnd.random() < 0.65:
            P2[i] += rnd.gauss(0, sig)
        elif i < nnarrow:
            T2[i] = min(tW, max(1e-4, T2[i] + rnd.gauss(0, sig/2)))
        else:
            T2[i] = min(math.pi/4, max(tW + 1e-4, T2[i] + rnd.gauss(0, sig)))
        o = obj(P2, T2)
        if o < cur or rnd.random() < math.exp(-(o - cur)/temp):
            P, T, cur = P2, T2, o
            if cur < best[0]:
                best = (cur, P[:], T[:])
    return best


if __name__ == '__main__':
    src = json.load(open(sys.argv[1]))
    P, T, L0 = src['P'], src['T'], src['L']
    chain = src['chain']; nnarrow = src['nnarrow']
    Ls = [float(v) for v in sys.argv[2].split(',')]
    out = sys.argv[3]
    rnd = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
    res = []
    Lprev = L0
    for L in Ls:
        P = [L/2 + (p - Lprev/2)*(L/Lprev) for p in P]
        b = anneal(P, T, L, chain, nnarrow, 6000, rnd)
        P, T = b[1], b[2]
        mx, _ = excess(P, T, L)
        cp = chain_pen(P, T, chain); ct = contain(P, T, L)
        print('L', L, 'maxF', round(mx, 5), 'slack', round(L - mx, 5), 'chainpen', round(cp, 7), 'contain', round(ct, 7), flush=True)
        res.append({'L': L, 'P': P, 'T': T, 'maxF': mx, 'chain': chain, 'nnarrow': nnarrow,
                    'chainpen': cp, 'contain': ct})
        Lprev = L
    json.dump(res, open(out, 'w'), indent=1)
