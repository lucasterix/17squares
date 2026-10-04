"""DISCOVERY ONLY (floats).  R4 plus line capacities in the two diagonal
directions as well (lines x+y = const and x-y = const): relaxation R4+D.
Signed rotations theta in (-pi/4, pi/4].  Narrow: |theta| <= tW.  Wide: |theta| > tW.
Objective: sum over 4 directions of max(0, max_s (sum chords - container chord))
+ box/chain/containment penalties.  Nothing here is a proof."""
import math, random, sys, json
from p1d_anneal import tW, V

R2 = math.sqrt(2)


def fold(phi):
    phi = phi % (math.pi/2)
    return min(phi, math.pi/2 - phi)


def trap(d, t):
    c, s = math.cos(t), math.sin(t)
    d = abs(d)
    if s < 1e-12:
        return 1.0 if d < 0.5 else 0.0
    if d <= (c - s)/2:
        return 1/c
    if d < (c + s)/2:
        return ((c + s)/2 - d)/(c*s)
    return 0.0


def cont_chord(alpha, s, L):
    # length of {z in [0,L]^2 : n.z = s}, n = (cos a, sin a)
    n = (math.cos(alpha), math.sin(alpha))
    P = [(0, 0), (L, 0), (L, L), (0, L)]
    vals = [n[0]*x + n[1]*y for x, y in P]
    if not (min(vals) < s < max(vals)):
        return 0.0
    pts = []
    for a, b in zip(P, P[1:] + P[:1]):
        va = n[0]*a[0] + n[1]*a[1]; vb = n[0]*b[0] + n[1]*b[1]
        if (va - s)*(vb - s) <= 0 and va != vb:
            r = (s - va)/(vb - va); pts.append((a[0] + r*(b[0] - a[0]), a[1] + r*(b[1] - a[1])))
    d = (-n[1], n[0]); pr = [d[0]*p[0] + d[1]*p[1] for p in pts]
    return max(pr) - min(pr)


ALPHAS = [0.0, math.pi/2, math.pi/4, 3*math.pi/4]


def dir_excess(X, Y, TH, L, alpha):
    n = (math.cos(alpha), math.sin(alpha))
    cen = [n[0]*x + n[1]*y for x, y in zip(X, Y)]
    tp = [fold(th - alpha) for th in TH]
    pts = set()
    for cc, t in zip(cen, tp):
        c, s = math.cos(t), math.sin(t)
        for a in ((c - s)/2, (c + s)/2):
            pts.add(cc - a); pts.add(cc + a)
    vals = [n[0]*x + n[1]*y for x in (0, L) for y in (0, L)]
    pts.update(vals); pts.add(sum(vals)/4)
    best = -9
    for sv in pts:
        tot = sum(trap(sv - cc, t) for cc, t in zip(cen, tp))
        e = tot - cont_chord(alpha, sv, L)
        if e > best:
            best = e
    return best


def wof(t):
    return math.cos(t) + math.sin(t)


def pens(X, Y, TH, L, chain):
    T = [fold(th) for th in TH]
    box = 0
    for a in range(len(X)):
        ha = 0.5/wof(T[a])
        for b in range(a):
            hb = 0.5/wof(T[b])
            ox = ha + hb - abs(X[a] - X[b]); oy = ha + hb - abs(Y[a] - Y[b])
            if ox > 0 and oy > 0:
                box += min(ox, oy)
    ch = 0
    for a, b in zip(chain, chain[1:]):
        need = (1/wof(T[a]) + 1/wof(T[b]))/2
        ch += max(0, need - (X[b] - X[a]))
    co = sum(max(0, wof(t)/2 - p) + max(0, p - L + wof(t)/2) for p, t in zip(X, T)) + \
        sum(max(0, wof(t)/2 - p) + max(0, p - L + wof(t)/2) for p, t in zip(Y, T))
    return box, ch, co


def objective(X, Y, TH, L, chain, margin=0.01):
    ex = [dir_excess(X, Y, TH, L, a) for a in ALPHAS]
    box, ch, co = pens(X, Y, TH, L, chain)
    return sum(max(0, e + margin) for e in ex) + 30*(box + ch + co), ex, (box, ch, co)


if __name__ == '__main__':
    src = json.load(open(sys.argv[1])); L = float(sys.argv[2]); seed = int(sys.argv[3]); steps = int(sys.argv[4])
    out = sys.argv[5]
    from fractions import Fraction as F
    sys.path.insert(0, '..')
    from cm9x_core import Sq
    sq = [Sq(F(r['tau']), F(r['cx']), F(r['cy'])) for r in src['squares']]
    X = [float(s.cx)*L/float(F(src['L'])) for s in sq]; Y = [float(s.cy)*L/float(F(src['L'])) for s in sq]
    TH = [2*math.atan(float(s.tau)) for s in sq]
    TH = [((th + math.pi/4) % (math.pi/2)) - math.pi/4 for th in TH]
    nar = [abs(th) <= tW for th in TH]
    chain = sorted(src['chain_x'], key=lambda i: X[i])
    rnd = random.Random(seed)
    # random signs for the narrow tilts as a start
    TH = [th*(1 if rnd.random() < 0.5 else -1) for th in TH]
    cur, ex, pp = objective(X, Y, TH, L, chain)
    best = (cur, X[:], Y[:], TH[:])
    print('start', round(cur, 4), [round(e, 4) for e in ex], pp, flush=True)
    for k in range(steps):
        temp = 0.02*(1 - k/steps) + 1e-5
        i = rnd.randrange(17); X2, Y2, TH2 = X[:], Y[:], TH[:]
        u = rnd.random()
        if u < 0.35: X2[i] += rnd.gauss(0, 0.02)
        elif u < 0.7: Y2[i] += rnd.gauss(0, 0.02)
        elif u < 0.8: TH2[i] = -TH2[i]
        else:
            th = TH2[i] + rnd.gauss(0, 0.01)
            if nar[i]: th = max(-tW, min(tW, th))
            else:
                th = ((th + math.pi/4) % (math.pi/2)) - math.pi/4
                if abs(th) <= tW: th = math.copysign(tW + 1e-3, th)
            TH2[i] = th
        o, _, _ = objective(X2, Y2, TH2, L, chain)
        if o < cur or rnd.random() < math.exp(-(o - cur)/temp):
            X, Y, TH, cur = X2, Y2, TH2, o
            if cur < best[0]:
                best = (cur, X[:], Y[:], TH[:])
        if k % 2000 == 0:
            print(k, round(cur, 4), round(best[0], 4), flush=True)
    _, X, Y, TH = best
    o, ex, pp = objective(X, Y, TH, L, chain)
    print('final', round(o, 5), 'excess per direction', [round(e, 4) for e in ex], 'box/chain/cont', pp)
    json.dump({'L': L, 'X': X, 'Y': Y, 'TH': TH, 'chain': chain}, open(out, 'w'), indent=1)
