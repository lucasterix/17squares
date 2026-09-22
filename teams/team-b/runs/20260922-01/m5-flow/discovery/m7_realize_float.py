"""DISCOVERY ONLY (floats): search an actual 1D realization (x-centres + tilts of all 17
squares) of the m=7 pattern Y:{q0,r3}, X1..X3:{q3,r0}, A-pairs (3,0,3,0,3,0,1), chain
E1-P1-P2-P3-E5, satisfying exactly the facts used by the eight-line argument:
  chord sums <= V on the 8 probe lines, J/I-sets as prescribed, walls, chain.
Also reports the maximum load over ALL vertical lines."""
import math, random, json, sys

V = 4.6756
S = 233653859 / 250000000
C0 = (0.871873853 + 0.87205656) / 2
H = 1.0; R = V - 4 * H
BETA = math.radians(8.28); DELTA = 1 / 64
q = [C0 + j * S for j in range(4)]; r = [V - x for x in q]
LINES = [q[0], r[3], q[1], r[2], q[2], r[1], q[3], r[0]]


def chord(t, u):
    u = abs(u)
    if t == 0:
        return 1.0 if u < 0.5 else 0.0
    c, s = math.cos(t), math.sin(t); w = c + s
    if u >= w / 2:
        return 0.0
    return min(1 / c, (w / 2 - u) / (c * s))


def w(t):
    return math.cos(t) + math.sin(t)


def ell(h, t):
    ww = w(t); return ww - h * (ww * ww - 1)


# squares: (name, type, tilt, x); J / I prescribed as sets of line indices
PAT = {'Y': {0, 1}, 'X1': {6, 7}, 'X2': {6, 7}, 'X3': {6, 7},
       'P1': {1, 2}, 'P2': {3, 4}, 'P3': {5, 6}}
APAIR = [{0, 1}] * 3 + [{2, 3}] * 3 + [{4, 5}] * 3 + [{6, 7}]


def slacks(st):
    """list of constraint slacks (>0 means satisfied with margin)"""
    out = []
    sq = st
    for nm, (tp, t, x) in sq.items():
        ww = 1.0 if t == 0 else w(t)
        out.append(x - ww / 2); out.append(V - ww / 2 - x)
        if tp == 'T':
            out.append(t - DELTA); out.append(BETA - t)
            half = ell(R, t) / 2
            J = PAT[nm]
        else:
            half = 0.5 if t == 0 else ell(H, t) / 2
            J = APAIR[int(nm[1:])]
        for L, pos in enumerate(LINES):
            d = abs(x - pos)
            out.append(half - d if L in J else d - half)
    # chain E1 P1 P2 P3 E5 (E1 = A0, E5 = A9)
    ch = ['A0', 'P1', 'P2', 'P3', 'A9']
    for a, b in zip(ch, ch[1:]):
        ta, tb = sq[a][1], sq[b][1]
        ha = 1 / (1.0 if ta == 0 else w(ta)); hb = 1 / (1.0 if tb == 0 else w(tb))
        out.append(sq[b][2] - sq[a][2] - (ha + hb) / 2)
    # line budgets
    for pos in LINES:
        out.append(V - sum(chord(t, x - pos) for (_, t, x) in sq.values()))
    return out


def init(rng):
    st = {'Y': ('T', BETA, w(BETA) / 2), 'P1': ('T', BETA, 1.4614), 'P2': ('T', BETA, 2.3436),
          'P3': ('T', BETA, 3.2257), 'X1': ('T', math.radians(3.5), 4.1409),
          'X2': ('T', math.radians(6.0), 4.1178), 'X3': ('T', math.radians(7.0), 4.1140)}
    xs = [0.5, 0.5, 0.5, 1.5, 1.5, 1.5, 2.45, 2.45, 2.45, 4.17]
    for i, x in enumerate(xs):
        st['A%d' % i] = ('A', 0.0, x)
    return st


def search(seed, iters):
    rng = random.Random(seed)
    st = init(rng)
    best = min(slacks(st))
    for it in range(iters):
        nm = rng.choice(list(st))
        tp, t, x = st[nm]
        sig = 0.01 * (1 - it / iters) + 1e-5
        nt = t
        if tp == 'T' and rng.random() < 0.4:
            nt = min(BETA, max(DELTA + 1e-9, t + rng.gauss(0, sig / 3)))
        nx = x + rng.gauss(0, sig)
        old = st[nm]; st[nm] = (tp, nt, nx)
        v = min(slacks(st))
        if v >= best:
            best = v
        else:
            st[nm] = old
    return best, st


def maxload(st):
    pts = set()
    for (_, t, x) in st.values():
        ww = 1.0 if t == 0 else w(t)
        c, s = math.cos(t), math.sin(t)
        for d in (ww / 2, (c - s) / 2 if t else 0.5):
            pts.add(x - d); pts.add(x + d)
    best = (0, None)
    for p in sorted(pts):
        for e in (-1e-9, 1e-9):
            s_ = p + e
            if 0 < s_ < V:
                L = sum(chord(t, x - s_) for (_, t, x) in st.values())
                if L > best[0]:
                    best = (L, s_)
    return best


if __name__ == '__main__':
    best, st = search(int(sys.argv[1]) if len(sys.argv) > 1 else 1, 60000)
    print('min slack', best)
    for nm in sorted(st, key=lambda k: st[k][2]):
        tp, t, x = st[nm]
        print('%3s %s tilt %.5f deg x %.6f' % (nm, tp, math.degrees(t), x))
    print('max load over all vertical lines: %.6f at %.4f (V=%.4f)' % (*maxload(st), V))
    json.dump({k: list(v) for k, v in st.items()}, open('m7_realization_float.json', 'w'), indent=1)
