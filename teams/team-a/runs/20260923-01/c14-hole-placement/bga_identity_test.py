"""Exact test (information, not a proof) of the identity used in Theorem BGA: for N axis-parallel
unit squares with disjoint interiors inside [0,V]^2, the union of their side-s centred cores covers
exactly N h^2 of the band grid G.  Random rational configurations (seeded); exact Fraction areas of
axis-parallel rectangles (cores are disjoint, so areas add).  usage: python3 bga_identity_test.py"""
import random
from fractions import Fraction as F
V = F(11689, 2500); S = F(3937, 4000); D_ = V - 4 * S; H = S - D_
BANDS = [(k * S + D_, (k + 1) * S) for k in range(4)]
def ov(a0, a1, b0, b1):
    return max(F(0), min(a1, b1) - max(a0, b0))
def core_grid_area(cx, cy):
    p0, p1, q0, q1 = cx - S / 2, cx + S / 2, cy - S / 2, cy + S / 2
    return sum(ov(p0, p1, *bx) for bx in BANDS) * sum(ov(q0, q1, *by) for by in BANDS)
random.seed(2026)
ok = True; tests = 0
for trial in range(300):
    N = random.randint(1, 16)
    cs = []
    tries = 0
    while len(cs) < N and tries < 20000:
        tries += 1
        cx = F(random.randint(5000, int(float(V - F(1, 2)) * 10000)), 10000)
        cy = F(random.randint(5000, int(float(V - F(1, 2)) * 10000)), 10000)
        if all(abs(cx - a) >= 1 or abs(cy - b) >= 1 for a, b in cs):
            cs.append((cx, cy))
    if len(cs) < N:
        continue
    tot = sum(core_grid_area(cx, cy) for cx, cy in cs)
    tests += 1
    if tot != N * H * H:
        ok = False
        print('MISMATCH', N, float(tot), float(N * H * H))
        break
print('configurations tested:', tests, 'BGA_IDENTITY', 'PASS' if ok else 'FAIL')
