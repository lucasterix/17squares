"""DISCOVERY ONLY (floats): continuation in L for the symmetric grid witness with
box-disjointness penalty.  Saves configurations to json.  Not a proof."""
import math, random, sys, json
import grid_anneal as G

def anneal(t, X, tw, xw, L, steps, rnd, temp0=0.01, sig=0.02):
    def obj(t, X, tw, xw):
        P, T = G.build(t, X, tw, xw)
        mx, tot = G.excess(P, T, L - 0.02)
        return (mx + 0.3*tot + 30*G.chainpen(t, X, tw, xw, L) + 30*G.contain_pen(t, X, tw, xw, L)
                + 30*G.box_pen(t, X, tw, xw))
    cur = obj(t, X, tw, xw); best = (cur, [r[:] for r in t], [r[:] for r in X], tw, xw)
    for k in range(steps):
        temp = temp0*(1 - k/steps) + 1e-6
        t2 = [r[:] for r in t]; X2 = [r[:] for r in X]; tw2, xw2 = tw, xw
        u = rnd.random()
        if u < 0.6:
            i, j = rnd.randrange(4), rnd.randrange(4); X2[i][j] += rnd.gauss(0, sig)
        elif u < 0.9:
            i = rnd.randrange(4); j = rnd.randrange(i, 4)
            t2[i][j] = min(G.tW, max(1e-3, t2[i][j] + rnd.gauss(0, sig/2)))
        elif u < 0.95:
            xw2 += rnd.gauss(0, sig)
        else:
            tw2 = min(math.pi/4, max(G.tW + 1e-3, tw2 + rnd.gauss(0, sig)))
        o = obj(t2, X2, tw2, xw2)
        if o < cur or rnd.random() < math.exp(-(o - cur)/temp):
            t, X, tw, xw, cur = t2, X2, tw2, xw2, o
            if cur < best[0]:
                best = (cur, [r[:] for r in t], [r[:] for r in X], tw, xw)
    return best

if __name__ == '__main__':
    seed = int(sys.argv[1]); Ls = [float(v) for v in sys.argv[2].split(',')]; out = sys.argv[3]
    G.BOXW = 20.0
    rnd = random.Random(seed)
    _, t, X, tw, xw = G.run(Ls[0], 30000, seed)
    res = []; Lprev = Ls[0]
    for L in Ls:
        X = [[L/2 + (v - Lprev/2)*L/Lprev for v in r] for r in X]; xw = L/2 + (xw - Lprev/2)*L/Lprev
        _, t, X, tw, xw = anneal(t, X, tw, xw, L, 8000, rnd)
        P, T = G.build(t, X, tw, xw)
        mx = G.maxF(P, T, L)
        rec = {'L': L, 't': t, 'X': X, 'tw': tw, 'xw': xw, 'maxF': mx,
               'chainpen': G.chainpen(t, X, tw, xw, L), 'contain': G.contain_pen(t, X, tw, xw, L),
               'boxpen': G.box_pen(t, X, tw, xw)}
        print('L', L, 'maxF', round(mx, 5), 'slack', round(L - mx, 5), 'chain', round(rec['chainpen'], 7),
              'contain', round(rec['contain'], 7), 'box', round(rec['boxpen'], 7), flush=True)
        res.append(rec); Lprev = L
    json.dump(res, open(out, 'w'), indent=1)
