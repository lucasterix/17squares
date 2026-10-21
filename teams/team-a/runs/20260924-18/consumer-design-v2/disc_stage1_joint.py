"""disc_stage1_joint.py -- DISCOVERY ONLY (floats; not evidence).  Team A run 20260924-18, consumer-design-v2.

Question: at INNERWIT78 (T0, T1 fixed), do there exist centres for the fourteen si12 tokens, in their Fix centre
boxes, satisfying jointly all Stage-1 (orientation-distance) inequalities
    token-token  |p - p'| >= (1 + w(Delta))/2 >= 1,
    T_i-token    |p - z_i| >= (1 + w(d_T(theta_i, tau)))/2,
    walls        centre at distance >= w(tau)/2 from each wall?
Variant 'tau0': all tokens tilt 0 (thresholds 1 and R_i = (1+w(t_i))/2, walls 1/2).
Variant 'relax': the weakest thresholds any tilt assignment can give (token-token 1, T-token
(1+w(t_i-1/64))/2, walls 1/2).  Infeasibility of 'relax' would indicate a Stage-1 joint rejection.
Method: penalty minimisation with box projection, random restarts, binary search on a uniform margin.
Usage: python3 disc_stage1_joint.py VARIANT L(V|L0) RESTARTS SEED
"""
import math
import random
import sys

V = 11689 / 2500
S = 3937 / 4000
D = V - 4 * S
H = {(0, 1), (1, 2)}
TOK = [(k, l) for k in range(4) for l in range(4) if (k, l) not in H]
MS = [388093 / 1000000, 502689 / 1280000]
ZS = [(2143266 / 1e6, 3105171 / 1e6), (1408515 / 1e6, 2392746 / 1e6)]


def wt(t):
    return math.cos(t) + math.sin(t)


def setup(variant, L):
    R = []
    for m in MS:
        t = 2 * math.atan(m)
        R.append((1 + wt(t)) / 2 if variant == 'tau0' else (1 + wt(t - 1 / 64)) / 2)
    boxes = []
    for (k, l) in TOK:
        bx = (max(k * S + S / 2, 0.5), min(k * S + D + S / 2, L - 0.5))
        by = (max(l * S + S / 2, 0.5), min(l * S + D + S / 2, L - 0.5))
        boxes.append((bx, by))
    return R, boxes


def slacks(P, R):
    out = []
    n = len(P)
    for i in range(n):
        for j in range(i + 1, n):
            out.append((math.dist(P[i], P[j]) - 1.0, ('tt', i, j)))
        for q in range(2):
            out.append((math.dist(P[i], ZS[q]) - R[q], ('T', q, i)))
    return out


def solve(R, boxes, margin, P, iters=4000, lr=0.05):
    n = len(P)
    P = [list(p) for p in P]
    for it in range(iters):
        G = [[0.0, 0.0] for _ in range(n)]
        tot = 0.0
        for i in range(n):
            for j in range(i + 1, n):
                dx, dy = P[i][0] - P[j][0], P[i][1] - P[j][1]
                r = math.hypot(dx, dy) + 1e-12
                v = 1.0 + margin - r
                if v > 0:
                    tot += v * v
                    G[i][0] -= 2 * v * dx / r; G[i][1] -= 2 * v * dy / r
                    G[j][0] += 2 * v * dx / r; G[j][1] += 2 * v * dy / r
            for q in range(2):
                dx, dy = P[i][0] - ZS[q][0], P[i][1] - ZS[q][1]
                r = math.hypot(dx, dy) + 1e-12
                v = R[q] + margin - r
                if v > 0:
                    tot += v * v
                    G[i][0] -= 2 * v * dx / r; G[i][1] -= 2 * v * dy / r
        if tot < 1e-18:
            break
        for i in range(n):
            (x0, x1), (y0, y1) = boxes[i]
            P[i][0] = min(max(P[i][0] - lr * G[i][0], x0), x1)
            P[i][1] = min(max(P[i][1] - lr * G[i][1], y0), y1)
    return P


def main():
    variant, Ls, restarts, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    L = V if Ls == 'V' else 4675 / 1000
    R, boxes = setup(variant, L)
    rng = random.Random(seed)
    best = None
    for r in range(restarts):
        P = [(rng.uniform(*bx), rng.uniform(*by)) for (bx, by) in boxes]
        for margin in (0.02, 0.01, 0.005, 0.002, 0.0):
            P = solve(R, boxes, margin, P)
        sl = slacks(P, R)
        mn = min(sl)
        if best is None or mn[0] > best[0][0]:
            best = (mn, P)
    mn, P = best
    print('variant %s L=%s R=%s' % (variant, Ls, ['%.6f' % r for r in R]))
    print('best min slack %.6e at %s' % (mn[0], mn[1]))
    sl = sorted(slacks(P, R))[:8]
    for v, tag in sl:
        print('  slack %.6e %s' % (v, (tag[0], TOK[tag[1]] if tag[0] == 'tt' else tag[1],
                                        TOK[tag[2]])))
    for (tok, p) in zip(TOK, P):
        print('  %s %.7f %.7f' % (tok, p[0], p[1]))


if __name__ == '__main__':
    main()
