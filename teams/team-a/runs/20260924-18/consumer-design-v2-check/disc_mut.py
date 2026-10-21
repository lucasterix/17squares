"""disc_mut.py -- DISCOVERY ONLY (floats; not evidence).  Team A run 20260924-18, consumer-design-v2-check.

Searches 14 tilt-0 token centres in the si12 Fix boxes at L0 with |p-p'| >= 1 + margin and |p - z_i| >= R_i + margin
for the INNERWIT78 T square(s) kept in a mutation (noT0: only T1; noT1: only T0; both: T0 and T1).
Penalty descent with random restarts; prints the best configuration as decimals for exact checking in k_mut.py.
Usage: python3 disc_mut.py {noT0|noT1|both} SEED
"""
import math
import random
import sys

V = 11689 / 2500
s = 3937 / 4000
d = V - 4 * s
L0 = 4.675
HOLES = {(0, 1), (1, 2)}
TOKS = [(k, l) for k in range(4) for l in range(4) if (k, l) not in HOLES]
Z = [(2.143266, 3.105171), (1.408515, 2.392746)]
M = [0.388093, 502689 / 1280000]


def width(m):
    c = (1 - m * m) / (1 + m * m)
    a = 2 * m / (1 + m * m)
    return c + a


R = [(1 + width(m)) / 2 for m in M]      # tilt-0 tokens: exact requirement


def rng(k):
    return max(k * s + s / 2, 0.5), min(k * s + d + s / 2, L0 - 0.5)


def run(keep, seed, margin=2e-3):
    random.seed(seed)
    box = {t: (rng(t[0]), rng(t[1])) for t in TOKS}
    best = None
    for rs in range(60):
        P = {t: [random.uniform(*box[t][0]), random.uniform(*box[t][1])] for t in TOKS}
        lr = 0.05
        for it in range(4000):
            G = {t: [0.0, 0.0] for t in TOKS}
            viol = 0.0
            for i, a in enumerate(TOKS):
                for b in TOKS[i + 1:]:
                    dx, dy = P[a][0] - P[b][0], P[a][1] - P[b][1]
                    r = math.hypot(dx, dy) + 1e-12
                    v = 1 + margin - r
                    if v > 0:
                        viol = max(viol, v)
                        G[a][0] -= v * dx / r; G[a][1] -= v * dy / r
                        G[b][0] += v * dx / r; G[b][1] += v * dy / r
                for j in keep:
                    dx, dy = P[a][0] - Z[j][0], P[a][1] - Z[j][1]
                    r = math.hypot(dx, dy) + 1e-12
                    v = R[j] + margin - r
                    if v > 0:
                        viol = max(viol, v)
                        G[a][0] -= 2 * v * dx / r; G[a][1] -= 2 * v * dy / r
            last = TOKS[-1]
            for t in TOKS:
                for q in range(2):
                    P[t][q] = min(max(P[t][q] - lr * G[t][q], box[t][q][0]), box[t][q][1])
            if viol == 0.0:
                break
            if it % 1000 == 999:
                lr *= 0.5
        if best is None or viol < best[0]:
            best = (viol, {t: tuple(P[t]) for t in TOKS})
        if viol == 0.0:
            break
    return best


if __name__ == '__main__':
    keep = {'noT0': [1], 'noT1': [0], 'both': [0, 1]}[sys.argv[1]]
    v, P = run(keep, int(sys.argv[2]))
    print('DISCOVERY %s seed %s max violation %.3e' % (sys.argv[1], sys.argv[2], v))
    print({t: ('%.6f' % p[0], '%.6f' % p[1]) for t, p in sorted(P.items())})
