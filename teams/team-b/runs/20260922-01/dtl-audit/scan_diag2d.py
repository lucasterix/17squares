"""FLOAT DISCOVERY ONLY. Exact-arrangement float scan of the aligned diagonal count
N(rho, t0) = sum_k floor(2 min(t_k, D - t_k)), D = V sqrt2, t_k = t0 + k rho, h = 1,
by probing around every vertex of the (rho, t0) arrangement (two lines on thresholds)."""
import math, itertools
V = 11689 / 2500; D = V * math.sqrt(2)
def N(rho, t0):
    tot = 0; k = 0
    while t0 + k * rho < D:
        t = t0 + k * rho
        if t > 0: tot += math.floor(2 * min(t, D - t) + 1e-13)
        k += 1
    return tot
thr = [j / 2 for j in range(0, 14)] + [D - j / 2 for j in range(0, 14)]
thr = [x for x in thr if 0 <= x <= D]
best = (99, None)
for k1, k2 in itertools.combinations(range(0, 9), 2):
    for a in thr:
        for b in thr:
            rho = (b - a) / (k2 - k1)
            if not (0.85 < rho < 1): continue
            t0 = a - k1 * rho
            if not (-1e-9 < t0 <= rho + 1e-9): continue
            for dr in (-1e-7, 0, 1e-7):
                for dt in (-1e-7, 0, 1e-7):
                    r, t = rho + dr, t0 + dt
                    if 0 < r < 1 and 0 < t <= r:
                        v = N(r, t)
                        if v < best[0]: best = (v, (r, t))
print("aligned diagonal, L = V: min N over arrangement probes =", best)
