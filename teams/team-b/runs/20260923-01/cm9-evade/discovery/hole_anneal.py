"""DISCOVERY ONLY (floats).  Can 16 interior-disjoint unit squares with tilt <= tW
be placed in [0,L]^2 leaving an open disk of radius r (default 1/2) free?
Penalty minimisation (SAT overlap depth, containment, disk clearance).  A zero
penalty found here would be only a float candidate; a positive minimum is only
evidence.  Nothing here is a proof."""
import math, random, sys, json

W = 2289/2000
tW = math.asin(W/math.sqrt(2)) - math.pi/4


def verts(x, y, th):
    c, s = math.cos(th), math.sin(th)
    return [(x + (a*c - b*s)/2, y + (a*s + b*c)/2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def sat_depth(P, Q, tha, thb):
    best = 1e9
    for th in (tha, thb):
        for n in ((math.cos(th), math.sin(th)), (-math.sin(th), math.cos(th))):
            pa = [n[0]*x + n[1]*y for x, y in P]; pb = [n[0]*x + n[1]*y for x, y in Q]
            o = min(max(pa) - min(pb), max(pb) - min(pa))
            if o <= 0:
                return 0.0
            best = min(best, o)
    return best


def disk_pen(cx, cy, x, y, th, r):
    # distance from (cx,cy) to the square (in its frame)
    c, s = math.cos(th), math.sin(th)
    u = (cx - x)*c + (cy - y)*s; v = -(cx - x)*s + (cy - y)*c
    du = max(abs(u) - 0.5, 0); dv = max(abs(v) - 0.5, 0)
    if du == 0 and dv == 0:
        dist = -min(0.5 - abs(u), 0.5 - abs(v))
    else:
        dist = math.hypot(du, dv)
    return max(0.0, r - dist)


def total(S, D, L, r):
    pen = 0.0
    P = [verts(*q) for q in S]
    for i in range(len(S)):
        x, y, th = S[i]; w = math.cos(th) + abs(math.sin(th))
        pen += max(0, w/2 - x) + max(0, x - L + w/2) + max(0, w/2 - y) + max(0, y - L + w/2)
        for j in range(i):
            pen += sat_depth(P[i], P[j], S[i][2], S[j][2])
        pen += disk_pen(D[0], D[1], x, y, th, r)
    pen += max(0, r - D[0]) + max(0, D[0] - L + r) + max(0, r - D[1]) + max(0, D[1] - L + r)
    return pen


if __name__ == '__main__':
    L = float(sys.argv[1]); seed = int(sys.argv[2]); steps = int(sys.argv[3])
    r = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
    rnd = random.Random(seed)
    g = [0.5 + k*(L - 1)/3 for k in range(4)]
    S = [[g[i] + rnd.gauss(0, 0.05), g[j] + rnd.gauss(0, 0.05), rnd.uniform(-tW, tW)] for i in range(4) for j in range(4)]
    mode = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    if mode == 0:
        D = [L/2 + rnd.gauss(0, 0.3), L/2 + rnd.gauss(0, 0.3)]
    else:
        # grid in [0,4]x[0,4] scaled into [0,L-1]x[0,L] and disk near the right edge / corner
        g2 = [0.5 + k*(L - 2)/3 for k in range(4)]
        S = [[g2[i] + rnd.gauss(0, 0.02), g[j] + rnd.gauss(0, 0.02), rnd.uniform(-0.02, 0.02)] for i in range(4) for j in range(4)]
        D = [L - 0.5, (L/2 if mode == 1 else 0.5) + rnd.gauss(0, 0.05)]
    cur = total(S, D, L, r); best = (cur, [s[:] for s in S], D[:])
    for k in range(steps):
        temp = 0.02*(1 - k/steps) + 1e-6
        S2 = [s[:] for s in S]; D2 = D[:]
        u = rnd.random()
        if u < 0.1:
            D2[rnd.randrange(2)] += rnd.gauss(0, 0.05)
        else:
            i = rnd.randrange(16); c = rnd.randrange(3)
            if c < 2:
                S2[i][c] += rnd.gauss(0, 0.03)
            else:
                S2[i][2] = max(-tW, min(tW, S2[i][2] + rnd.gauss(0, 0.02)))
        o = total(S2, D2, L, r)
        if o < cur or rnd.random() < math.exp(-(o - cur)/temp):
            S, D, cur = S2, D2, o
            if cur < best[0]:
                best = (cur, [s[:] for s in S], D[:])
    print('L', L, 'r', r, 'seed', seed, 'best penalty', round(best[0], 6), 'disk', [round(v, 3) for v in best[2]])
    json.dump({'L': L, 'r': r, 'S': best[1], 'D': best[2], 'pen': best[0]},
              open('hole_L%s_s%d_m%s.json' % (sys.argv[1], seed, sys.argv[5] if len(sys.argv) > 5 else '0'), 'w'), indent=1)
