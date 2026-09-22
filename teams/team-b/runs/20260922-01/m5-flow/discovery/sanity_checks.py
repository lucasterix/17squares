# DISCOVERY / SANITY ONLY (not part of the certificate)
import sys, random, math
sys.path.insert(0, '..')
import certify_m5 as C
from itertools import product
# 1) brute-force max_A over ALL interval multisets (sizes 2..4) for random small caps
def brute(caps, nA):
    # greedy-free exact: DFS over interval types with counts
    types = C.INTS
    best = 0
    def dfs(i, rem, cnt):
        nonlocal best
        best = max(best, cnt)
        if i == len(types) or best >= nA: return
        I = types[i]
        k = min(rem[L] for L in I)
        for t in range(k, -1, -1):
            r2 = list(rem)
            for L in I: r2[L] -= t
            dfs(i + 1, r2, cnt + t)
            if best >= nA: return
    dfs(0, list(caps), 0)
    return best
rng = random.Random(1)
bad = 0
for _ in range(300):
    caps = [rng.randint(0, 4) for _ in range(8)]
    m = C.max_A(caps)
    b = brute(caps, 99)
    if m != b: bad += 1; print('MISMATCH', caps, m, b)
print('max_A vs brute force mismatches:', bad)
# 2) sampled chord lower bounds used in the squeeze (row F1, floats)
def chord(t, u):
    c, s = math.cos(t), math.sin(t); u = abs(u)
    if u >= (c + s) / 2: return 0.0
    return min(1 / c, ((c + s) / 2 - u) / (c * s))
V = 4.6756; S = 0.934615436; cmin, cmax = 0.871873853, 0.87205656
delta, beta = 1 / 64, math.radians(8.28); H = 1.0; R = V - 4 * H
Ymin_cert = 0.93823
worst = 9
for _ in range(200000):
    c = rng.uniform(cmin, cmax); q0 = c; r3 = V - c - 3 * S
    t = rng.uniform(delta, beta); w = math.cos(t) + math.sin(t)
    lR = w - R * (w * w - 1)
    y = rng.uniform(w / 2, q0 + lR / 2)   # wall and q0 in K_R(Y)
    worst = min(worst, chord(t, r3 - y))
print('min sampled Y chord at r3: %.6f (certified lower bound ~%.5f)' % (worst, Ymin_cert))
# P-chord at fixed offset is >= min(1, psi_beta(u)) for all tilts <= beta
viol = 0
for _ in range(200000):
    u = rng.uniform(0, 0.5); t = rng.uniform(delta, beta)
    cb, sb = math.cos(beta), math.sin(beta)
    lb = min(1, ((cb + sb) / 2 - u) / (cb * sb))
    if chord(t, u) < lb - 1e-12: viol += 1
print('violations of chord_t(u) >= min(1, psi_beta(u)):', viol)
