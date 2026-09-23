"""HEURISTIC check of the corner-phase lemma: a unit square of tilt t misses at most one of the four
corner lattices (p + sZ^2, p in {d,s}^2) iff d cos t + s sin t < 1 (approx 17.48 deg)."""
import math, random
V = 11689/2500; s = 3937/4000; d = V - 4*s; h = s - d
def N(p, t, cx, cy):
    tr = math.radians(t); c = math.cos(tr); sn = math.sin(tr); n = 0
    for i in range(-2, 8):
        for j in range(-2, 8):
            a = p[0] + i*s - cx; b = p[1] + j*s - cy
            if abs(a*c + b*sn) < 0.5 and abs(-a*sn + b*c) < 0.5: n += 1
    return n
P = [(d, d), (s, d), (d, s), (s, s)]
rnd = random.Random(1)
for T in (17.3, 17.45, 17.55, 17.8):
    worst = 0
    for _ in range(200000):
        t = T; cx = rnd.uniform(2, 3); cy = rnd.uniform(2, 3)
        miss = sum(1 for p in P if N(p, t, cx, cy) == 0)
        worst = max(worst, miss)
    thr = d*math.cos(math.radians(T)) + s*math.sin(math.radians(T))
    print(f"T={T}: max corner phases missed {worst}; d cos T + s sin T = {thr:.5f}")
