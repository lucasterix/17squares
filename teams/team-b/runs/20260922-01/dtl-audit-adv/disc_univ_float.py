"""FLOAT DISCOVERY ONLY (not a certificate).  Reach of single-direction DTL with
UNIVERSALLY admissible parameters (0 < h <= 1, rho < min(1, sqrt2 - h)) over directions
beta = fold(phi) in [0, 45] deg: largest L with min_{c0} N(L) <= 16.
Level sets: {S >= m h} = [m h s c, L(c+s) - m h s c] (closed) for m h <= L/c (beta > 0);
(0, L) (open) for m h <= L (beta = 0).  Min over c0 by evaluating between breakpoints."""
import math, sys

def minN(L, b, h, rho):
    c, s = math.cos(b), math.sin(b)
    if s < 1e-12:
        q = math.floor(L / h + 1e-12)
        # lines in open (0, L): min over c0 is ceil(L/rho) - 1
        return q * (math.ceil(L / rho - 1e-12) - 1)
    E = L * (c + s); sig = s * c
    ivs = []
    m = 1
    while m * h <= L / c + 1e-12:
        ivs.append((m * h * sig, E - m * h * sig)); m += 1
    bps = sorted({(a % rho) for a, _ in ivs} | {(bb % rho) for _, bb in ivs})
    bps.append(bps[0] + rho)
    best = 10 ** 9
    for i in range(len(bps) - 1):
        c0 = (bps[i] + bps[i + 1]) / 2
        n = 0
        for a, bb in ivs:
            n += max(0, math.floor((bb - c0) / rho) - math.ceil((a - c0) / rho) + 1)
        best = min(best, n)
    return best

def reach(b, h, rho, lo=2.5, hi=4.6):
    if minN(lo, b, h, rho) > 16: return None
    for _ in range(40):
        mid = (lo + hi) / 2
        if minN(mid, b, h, rho) <= 16: lo = mid
        else: hi = mid
    return lo

best = (0, None)
per_beta = {}
for bd in [x * 0.5 for x in range(0, 91)]:
    b = math.radians(bd)
    bb = 0
    for i in range(1, 121):
        h = 0.2 + 0.8 * i / 120
        r = min(1.0, math.sqrt(2) - h)
        for j in range(0, 40):
            rho = r * (1 - 1e-9) * (0.55 + 0.45 * j / 39)
            L = reach(b, h, rho)
            if L and L > bb: bb = L; arg = (h, rho)
    per_beta[bd] = (bb, arg)
    if bb > best[0]: best = (bb, (bd, arg))
for bd in [0, 1, 2, 5, 10, 15, 20, 25, 30, 35, 40, 45]:
    print(f"beta={bd:5.1f} deg: universal reach ~ {per_beta[bd][0]:.5f} (h, rho) ~ {per_beta[bd][1]}")
print("overall max (float):", best, " 5/sqrt2 =", 5 / math.sqrt(2))
