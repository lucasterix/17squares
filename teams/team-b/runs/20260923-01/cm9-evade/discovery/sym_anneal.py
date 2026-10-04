"""DISCOVERY ONLY: x<->y symmetric R4 search.  8 symmetric pairs of narrow squares
(x_i,y_i,t_i) and (y_i,x_i,t_i) plus one wide square on the diagonal (xw,xw,tw).
F_y = F_x automatically.  Chain along x given by 5 narrow indices.  Not a proof."""
import math, random, sys, json
import r4_anneal as R
from p1d_anneal import tW, V
def expand(A, xw, tw):
    X, Y, T = [], [], []
    for (x, y, t) in A:
        X += [x, y]; Y += [y, x]; T += [t, t]
    X.append(xw); Y.append(xw); T.append(tw)
    return X, Y, T
def obj(A, xw, tw, L, chain):
    X, Y, T = expand(A, xw, tw)
    mx, tot = R.excess(X, T, L - 0.02)
    return mx + 0.3*tot + 30*R.chainpen(X, T, chain) + 30*(R.contain(X, T, L) + R.contain(Y, T, L)) + 30*R.boxpen(X, Y, T), mx
if __name__ == '__main__':
    L = float(sys.argv[1]); seed = int(sys.argv[2]); steps = int(sys.argv[3]); out = sys.argv[4]
    rnd = random.Random(seed)
    pos = [0.57, 1.5, 2.4, 3.3, 4.1]
    # chain: squares 0,2,4,6,8 are the x-parts of pairs 0..4 (index 2k in expansion)
    A = []
    for k in range(8):
        x = pos[k % 5] if k < 5 else rnd.uniform(0.6, 4.0)
        A.append([x*L/V, rnd.uniform(0.6, 4.0)*L/V, rnd.uniform(0.01, tW)])
    xw, tw = 3.95*L/V, math.radians(30)
    chain = [0, 2, 4, 6, 8]
    cur, _ = obj(A, xw, tw, L, chain); best = (cur, [a[:] for a in A], xw, tw)
    for k in range(steps):
        temp = 0.03*(1 - k/steps) + 1e-5
        A2 = [a[:] for a in A]; xw2, tw2 = xw, tw
        u = rnd.random(); i = rnd.randrange(8)
        if u < 0.35: A2[i][0] += rnd.gauss(0, 0.03)
        elif u < 0.7: A2[i][1] += rnd.gauss(0, 0.03)
        elif u < 0.85: A2[i][2] = min(tW, max(1e-4, A2[i][2] + rnd.gauss(0, 0.01)))
        elif u < 0.95: xw2 += rnd.gauss(0, 0.02)
        else: tw2 = min(math.pi/4, max(tW + 1e-4, tw2 + rnd.gauss(0, 0.02)))
        o, _ = obj(A2, xw2, tw2, L, chain)
        if o < cur or rnd.random() < math.exp(-(o - cur)/temp):
            A, xw, tw, cur = A2, xw2, tw2, o
            if cur < best[0]: best = (cur, [a[:] for a in A], xw, tw)
    _, A, xw, tw = best
    X, Y, T = expand(A, xw, tw)
    o, mx = obj(A, xw, tw, L, chain)
    print('L', L, 'seed', seed, 'maxF', round(mx, 5), 'slack', round(L - mx, 5), 'box', round(R.boxpen(X, Y, T), 6),
          'chain', round(R.chainpen(X, T, chain), 6), 'cont', round(R.contain(X, T, L) + R.contain(Y, T, L), 6),
          'wide', round(xw, 4), round(math.degrees(tw), 2))
    json.dump({'L': L, 'X': X, 'Y': Y, 'T': T, 'chain': chain, 'nnarrow': 16}, open(out, 'w'), indent=1)
