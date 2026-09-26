"""a4-lemmas: D4 images of the E1 core are far from the E1 core (FLOAT, 80-digit input).
For g in D4\{id}: d(g) = max_{i in C13} min_{j in C13} dist(g.Q_i, Q_j), dist = max(|da|_inf, |dth|_{pi/2}).
If d(g) > 2*rho0 then the (g, matching) of a packing within rho0 of E1 is unique."""
import numpy as np
from geom import Z0, U
CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
def pose(i): return np.array([Z0[3*i], Z0[3*i+1], Z0[3*i+2]])
def apply(g, p):
    rot, refl = g; x, y, a = p
    if refl: x, a = U - x, -a
    for _ in range(rot): x, y, a = U - y, x, a + np.pi/2
    return np.array([x, y, a])
def dist(p, q):
    da = (p[2] - q[2] + np.pi/4) % (np.pi/2) - np.pi/4
    return max(abs(p[0]-q[0]), abs(p[1]-q[1]), abs(da))
res = []
for refl in (0, 1):
    for rot in range(4):
        if (rot, refl) == (0, 0): continue
        d = max(min(dist(apply((rot, refl), pose(i)), pose(j)) for j in CORE) for i in CORE)
        res.append(((rot, refl), d)); print("g=(rot %d, refl %d): d(g) = %.4f" % (rot, refl, d))
print("min_g d(g) = %.4f" % min(r[1] for r in res))
# also: min distance between distinct E1 core centres (matching uniqueness within one g)
cmin = min(np.hypot(*(pose(i)[:2]-pose(j)[:2])) for i in CORE for j in CORE if i < j)
print("min centre distance within E1 core = %.4f" % cmin)
