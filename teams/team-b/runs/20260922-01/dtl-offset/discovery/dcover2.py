# DISCOVERY ONLY (floats): union of the four concurrent three-line triples -- boundary-biased sampling over many folds.
import math, random, sys
import dgeom as G
from dcover import conc_certified, inside_open

random.seed(2)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
TR = (('x', 'y', 's'), ('x', 'y', 'd'), ('x', 's', 'd'), ('y', 's', 'd'))
for deg in (0.5, 2, 5, 10, 15, 20, 25, 26.5, 28, 30, 33, 36.6, 39.8, 42, 44, 44.9):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    miss = []
    per = [0, 0, 0, 0]
    for _ in range(N):
        u, v = random.uniform(-.5, .5), random.uniform(-.5, .5)
        if random.random() < 0.7:     # push towards the boundary / vertices
            u = math.copysign(0.5 - (0.5 - abs(u)) ** 3 * 4, u)
            if random.random() < 0.5:
                v = math.copysign(0.5 - (0.5 - abs(v)) ** 3 * 4, v)
        u *= (1 - 1e-9); v *= (1 - 1e-9)
        m = (c * u - s * v, s * u + c * v)
        ok = False
        for k, tr in enumerate(TR):
            if conc_certified(m, c, s, tr):
                per[k] += 1
                ok = True
        if not ok:
            miss.append((round(u, 5), round(v, 5)))
    print('fold %5.1f deg: uncovered %d / %d  per-triple %s  e.g. %s' % (deg, len(miss), N, [round(p / N, 3) for p in per], miss[:3]), flush=True)
