"""DISCOVERY ONLY (floats).  Symmetric 4x4 grid + one wide square.

Square (i,j), i,j in 0..3: tilt t[i][j] = t[j][i] (narrow, <= tW), x-centre X[i][j],
y-centre X[j][i].  Wide square: tilt tw, centre (xw, xw).  Then the multiset of
(tilt, y-centre) over row j equals that of (tilt, x-centre) over column j, so the
horizontal-line density equals the vertical-line density.  Chain along x:
(0,0),(1,0),wide,(2,0),(3,0) with box sides 1/w (disjoint, ordered).
Objective: max_x F(x) - L (must be <= 0), chain penalty.  Nothing here is a proof.
"""
import math, random, sys
from p1d_anneal import chord, tW, V


def build(t, X, tw, xw):
    P, T = [], []
    for i in range(4):
        for j in range(4):
            P.append(X[i][j]); T.append(t[min(i, j)][max(i, j)])
    P.append(xw); T.append(tw)
    return P, T


def maxF(P, T, L):
    pts = []
    for p, tt in zip(P, T):
        c, s = math.cos(tt), math.sin(tt)
        for a in ((c - s)/2, (c + s)/2):
            pts += [p - a, p + a]
    return max(sum(chord(x, p, tt) for p, tt in zip(P, T)) for x in pts)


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


def w_of(tt):
    return math.cos(tt) + math.sin(tt)


def chainpen(t, X, tw, xw, L):
    seq = [(X[0][0], t[0][0]), (X[1][0], t[0][1]), (xw, tw), (X[2][0], t[0][2]), (X[3][0], t[0][3])]
    pen = 0
    for (pa, ta), (pb, tb) in zip(seq, seq[1:]):
        need = (1/w_of(ta) + 1/w_of(tb))/2
        pen += max(0, need - (pb - pa))
    return pen


def contain_pen(t, X, tw, xw, L):
    pen = 0
    for i in range(4):
        for j in range(4):
            w = w_of(t[min(i, j)][max(i, j)])
            pen += max(0, w/2 - X[i][j]) + max(0, X[i][j] - (L - w/2))
    w = w_of(tw)
    pen += max(0, w/2 - xw) + max(0, xw - (L - w/2))
    return pen


def box_pen(t, X, tw, xw):
    B = []
    for i in range(4):
        for j in range(4):
            h = 0.5/w_of(t[min(i, j)][max(i, j)])
            B.append((X[i][j], X[j][i], h))
    B.append((xw, xw, 0.5/w_of(tw)))
    pen = 0
    for a in range(len(B)):
        for b in range(a):
            ox = B[a][2] + B[b][2] - abs(B[a][0] - B[b][0])
            oy = B[a][2] + B[b][2] - abs(B[a][1] - B[b][1])
            if ox > 0 and oy > 0:
                pen += min(ox, oy)
    return pen


BOXW = 0.0


def run(L, steps, seed, fixwide=None):
    rnd = random.Random(seed)
    t = [[0.0]*4 for _ in range(4)]
    for i in range(4):
        for j in range(i, 4):
            t[i][j] = rnd.uniform(0.02, tW)
    base = [0.58, 1.6, 3.05, 4.1]
    X = [[base[i]*L/V + rnd.gauss(0, 0.05) for j in range(4)] for i in range(4)]
    tw = math.pi/4 - 0.05 if fixwide is None else fixwide
    xw = L/2

    def obj(t, X, tw, xw):
        P, T = build(t, X, tw, xw)
        mx, tot = excess(P, T, L - 0.03)
        return mx + 0.3*tot + 20*chainpen(t, X, tw, xw, L) + 20*contain_pen(t, X, tw, xw, L) + BOXW*box_pen(t, X, tw, xw)

    cur = obj(t, X, tw, xw); best = (cur, [r[:] for r in t], [r[:] for r in X], tw, xw)
    temp = 0.03
    for k in range(steps):
        t2 = [r[:] for r in t]; X2 = [r[:] for r in X]; tw2, xw2 = tw, xw
        u = rnd.random()
        if u < 0.6:
            i, j = rnd.randrange(4), rnd.randrange(4)
            X2[i][j] += rnd.gauss(0, 0.03)
        elif u < 0.9:
            i = rnd.randrange(4); j = rnd.randrange(i, 4)
            t2[i][j] = min(tW, max(1e-3, t2[i][j] + rnd.gauss(0, 0.01)))
        elif u < 0.95:
            xw2 += rnd.gauss(0, 0.02)
        elif fixwide is None:
            tw2 = min(math.pi/4, max(tW + 1e-3, tw2 + rnd.gauss(0, 0.02)))
        o = obj(t2, X2, tw2, xw2)
        if o < cur or rnd.random() < math.exp(-(o - cur)/temp):
            t, X, tw, xw, cur = t2, X2, tw2, xw2, o
            if cur < best[0]:
                best = (cur, [r[:] for r in t], [r[:] for r in X], tw, xw)
        temp = 0.03*(1 - k/steps) + 1e-5
    return best


if __name__ == '__main__':
    L = float(sys.argv[1]); steps = int(sys.argv[2]); seed = int(sys.argv[3])
    if len(sys.argv) > 4:
        BOXW = float(sys.argv[4])
    b = run(L, steps, seed)
    _, t, X, tw, xw = b
    P, T = build(t, X, tw, xw)
    mx = maxF(P, T, L)
    print('L', L, 'seed', seed, 'maxF', round(mx, 5), 'slack', round(L - mx, 5),
          'chainpen', round(chainpen(t, X, tw, xw, L), 6), 'contain', round(contain_pen(t, X, tw, xw, L), 6), 'boxpen', round(box_pen(t, X, tw, xw), 6))
    print('tw deg', round(math.degrees(tw), 3), 'xw', round(xw, 4))
    for i in range(4):
        print('col', i, [(round(X[i][j], 4), round(math.degrees(t[min(i, j)][max(i, j)]), 3)) for j in range(4)])
